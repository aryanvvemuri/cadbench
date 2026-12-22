"""Geometry helpers for contract checks. Interfaces are fixed; see docstrings.

NOT used by tasks/*/truth.py, which must stay independent.
"""

from __future__ import annotations

from itertools import combinations
from pathlib import Path

import numpy as np
import trimesh
from build123d import Compound, Face, Location, Plane, Shape, Solid, Wire, import_brep, import_step
from nanocct.Bnd import Bnd_Box
from nanocct.BRep import BRep_Tool
from nanocct.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Cut
from nanocct.BRepBndLib import BRepBndLib
from nanocct.BRepBuilderAPI import BRepBuilderAPI_Copy, BRepBuilderAPI_MakeFace
from nanocct.BRepCheck import BRepCheck_Analyzer, BRepCheck_NoError, BRepCheck_Shell
from nanocct.BRepExtrema import BRepExtrema_DistShapeShape
from nanocct.BRepGProp import BRepGProp
from nanocct.BRepMesh import BRepMesh_IncrementalMesh
from nanocct.gp import gp_Dir, gp_Pln, gp_Pnt
from nanocct.GProp import GProp_GProps
from nanocct.TopAbs import TopAbs_FACE, TopAbs_REVERSED, TopAbs_SHELL, TopAbs_SOLID
from nanocct.TopExp import TopExp_Explorer
from nanocct.TopLoc import TopLoc_Location
from nanocct import TopoDS
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

from .schemas import Primitive, Vec


class GeometryError(RuntimeError):
    """The kernel could not answer. Callers must treat this as a failed check."""


class MeshingError(GeometryError):
    """Triangulation failed or left open edges at this tolerance; a finer one may work."""


# ---------------------------------------------------------------- small kernel helpers
def _explore(shape, kind, avoid=None) -> list:
    """Sub-shapes (raw TopoDS) of one kind, optionally only those outside `avoid` parents."""
    ex = TopExp_Explorer(shape, kind) if avoid is None else TopExp_Explorer(shape, kind, avoid)
    out = []
    while ex.More():
        out.append(ex.Current())
        ex.Next()
    return out


def raw_solids(shape) -> list:
    """The TopoDS solids inside a build123d or raw shape."""
    raw = shape.wrapped if isinstance(shape, Shape) else shape
    if raw is None or raw.IsNull():
        return []
    return [TopoDS.Solid(s) for s in _explore(raw, TopAbs_SOLID)]


def signed_volume(raw) -> float:
    """Negative for inside-out shells."""
    props = GProp_GProps()
    BRepGProp.VolumeProperties_s(raw, props)
    return float(props.Mass())


def mesh_volume(raw) -> float:
    """Volume from a fine triangle mesh. The kernel's own integration can be 0.1 % or more off on
    solids with wavy spline faces, and differently so once a boolean has re-cut those faces."""
    return float(sum(to_mesh(Solid(s), linear=0.01, angular=0.1).volume for s in raw_solids(raw)))


def centroid(shapes: list) -> Vec | None:
    total, acc = 0.0, np.zeros(3)
    for s in shapes:
        props = GProp_GProps()
        BRepGProp.VolumeProperties_s(s, props)
        v, c = props.Mass(), props.CentreOfMass()
        total += v
        acc += v * np.array([c.X(), c.Y(), c.Z()])
    if total <= 0:
        return None
    return tuple(float(x) for x in acc / total)


def _bounds(raw) -> tuple[np.ndarray, np.ndarray]:
    """Conservative (not tight) bounding box."""
    box = Bnd_Box()
    BRepBndLib.Add_s(raw, box)
    if box.IsVoid():
        raise GeometryError("shape has no bounding box")
    lo, hi = box.CornerMin(), box.CornerMax()
    return np.array([lo.X(), lo.Y(), lo.Z()]), np.array([hi.X(), hi.Y(), hi.Z()])


def boolean(op_type, a, b, label: str):
    """Run a two-argument BRepAlgoAPI operation, refusing null or invalid results."""
    op = op_type(a, b)
    if not op.IsDone() or op.HasErrors():
        raise GeometryError(f"boolean {label} failed")
    out = op.Shape()
    if out is None or out.IsNull():
        raise GeometryError(f"boolean {label} returned a null shape")
    if _explore(out, TopAbs_SOLID) and not BRepCheck_Analyzer(out).IsValid():
        raise GeometryError(f"boolean {label} produced an invalid shape")
    return out


def common_solids(a: Shape, b: Shape) -> list:
    """Raw solids of a∩b, computed per solid pair and cross-checked against a−b."""
    sa, sb = raw_solids(a), raw_solids(b)
    if not sa or not sb:
        raise GeometryError("overlap needs two shapes that contain solids")
    out: list = []
    others = [(y, signed_volume(y), _bounds(y)) for y in sb]
    for x in sa:
        vx, (xlo, xhi) = signed_volume(x), _bounds(x)
        for y, vy, (ylo, yhi) in others:
            if np.any(xlo > yhi) or np.any(ylo > xhi):
                continue
            if not (vx > 0 and vy > 0):
                raise GeometryError("solid with non-positive volume in boolean")
            common = raw_solids(boolean(BRepAlgoAPI_Common, x, y, "common"))
            vc = sum(signed_volume(s) for s in common)
            tol = max(0.05, 1e-5 * vx)
            if not -tol <= vc <= min(vx, vy) + tol:
                raise GeometryError(f"common volume {vc:.4g} is outside [0, {min(vx, vy):.4g}]")
            # An empty or partial common is only believed if a−b accounts for the rest of a.
            cut = boolean(BRepAlgoAPI_Cut, x, y, "cut")
            vd = sum(signed_volume(s) for s in raw_solids(cut))
            if not abs(vd + vc - vx) <= tol and not _adds_up(x, common, cut):
                raise GeometryError(
                    f"inconsistent boolean: |a-b| {vd:.6g} + |a&b| {vc:.6g} != |a| {vx:.6g}"
                )
            out.extend(common)
    return out


def _adds_up(x, common: list, cut) -> bool:
    """Second opinion on |x| = |common| + |cut|, by triangle meshes."""
    try:
        whole = mesh_volume(x)
        parts = sum(mesh_volume(s) for s in common) + mesh_volume(cut)
    except MeshingError:
        return False
    return abs(parts - whole) <= max(0.3, 3e-5 * whole)


def compound_of(solids: list) -> Compound:
    return Compound([Solid(s) for s in solids])


# ---------------------------------------------------------------- public interface
def load_step(path: str | Path) -> Shape:
    """Import a STEP or BREP file. Raises ValueError if it is unreadable or holds no solid."""
    is_brep = Path(path).suffix.lower() == ".brep"
    reader = import_brep if is_brep else import_step
    kind = "BREP" if is_brep else "STEP"
    try:
        shape = reader(path)
        found = raw_solids(shape)
    except Exception as exc:
        raise ValueError(f"cannot read {kind} file {path}: {exc}") from exc
    if not found:
        raise ValueError(f"{kind} file {path} holds no solid")
    return shape


def make_primitive(p: Primitive) -> Solid:
    """Build the primitive in absolute coordinates (cylinders/tubes work on any axis)."""
    if p.kind == "box":
        size = [h - l for l, h in zip(p.min, p.max)]
        if not min(size) > 0:
            raise ValueError(f"box has non-positive size {size}")
        return Solid.make_box(*size, Plane(origin=p.min))
    start, end = np.array(p.start, float), np.array(p.end, float)
    length = float(np.linalg.norm(end - start))
    if not length > 0:
        raise ValueError(f"{p.kind} has zero length")
    axis = (end - start) / length
    plane = Plane(origin=tuple(start), z_dir=tuple(axis))
    if p.kind == "cylinder":
        if not p.diameter > 0:
            raise ValueError("cylinder diameter must be positive")
        return Solid.make_cylinder(p.diameter / 2, length, plane)
    if not 0 < p.inner_diameter < p.outer_diameter:
        raise ValueError("tube needs 0 < inner_diameter < outer_diameter")
    outer = Solid.make_cylinder(p.outer_diameter / 2, length, plane)
    longer = Plane(origin=tuple(start - axis), z_dir=tuple(axis))
    inner = Solid.make_cylinder(p.inner_diameter / 2, length + 2, longer)
    result = raw_solids(boolean(BRepAlgoAPI_Cut, outer.wrapped, inner.wrapped, "tube"))
    if len(result) != 1:
        raise GeometryError("tube construction did not give one solid")
    return Solid(result[0])


def primitive_volume(p: Primitive) -> float:
    """Analytic volume."""
    if p.kind == "box":
        return float(np.prod([h - l for l, h in zip(p.min, p.max)]))
    length = float(np.linalg.norm(np.subtract(p.end, p.start)))
    if p.kind == "cylinder":
        return float(np.pi / 4 * p.diameter**2 * length)
    return float(np.pi / 4 * (p.outer_diameter**2 - p.inner_diameter**2) * length)


def validity_errors(shape: Shape) -> list[str]:
    """[] if BRepCheck passes, all shells are closed, every solid has positive volume,
    and solids do not overlap each other. Otherwise human-readable reasons."""
    solids = raw_solids(shape)
    if not solids:
        return ["shape contains no solid"]
    errors: list[str] = []
    if not BRepCheck_Analyzer(shape.wrapped).IsValid():
        errors.append("BRepCheck reports an invalid shape")
    loose = len(_explore(shape.wrapped, TopAbs_FACE, TopAbs_SOLID))
    if loose:
        errors.append(f"{loose} face(s) do not belong to any solid")
    for i, solid in enumerate(solids):
        shells = [TopoDS.Shell(s) for s in _explore(solid, TopAbs_SHELL)]
        if any(BRepCheck_Shell(s).Closed() != BRepCheck_NoError for s in shells):
            errors.append(f"solid {i} has an open shell")
            continue
        volume = signed_volume(solid)
        if not volume > 0:
            errors.append(f"solid {i} has non-positive volume {volume:.4g}")
        outer = sum(1 for s in shells if signed_volume(s) > 0)
        if outer != 1:
            errors.append(f"solid {i} has {outer} outer shells (disjoint or inside-out pieces)")
    if not errors:
        for (i, a), (j, b) in combinations(enumerate(solids), 2):
            volume, _ = overlap(Solid(a), Solid(b))
            if volume > 1e-3:
                errors.append(f"solids {i} and {j} overlap by {volume:.4g} mm^3")
    return errors


def overlap(a: Shape, b: Shape) -> tuple[float, Vec | None]:
    """(volume of a∩b in mm^3, centroid of it or None). Robust to empty results, to
    boolean results that are lists/compounds, and to touching-only contact (0 volume).
    Must raise GeometryError, never return 0, when the kernel boolean fails."""
    try:
        common = common_solids(a, b)
        volume = float(sum(signed_volume(s) for s in common))
        if not np.isfinite(volume):
            raise GeometryError("overlap volume is not finite")
        if volume <= 1e-9:
            return 0.0, None
        return volume, centroid(common)
    except GeometryError:
        raise
    except Exception as exc:
        raise GeometryError(f"overlap failed: {exc}") from exc


def min_distance(a: Shape, b: Shape) -> tuple[float, Vec | None]:
    """BRepExtrema distance and nearest point on a. 0.0 when they overlap or one contains the other."""
    volume, centre = overlap(a, b)
    if volume > 1e-6:
        return 0.0, centre
    best, point = np.inf, None
    for x in raw_solids(a):
        for y in raw_solids(b):
            calc = BRepExtrema_DistShapeShape(x, y)
            if not calc.IsDone() or calc.NbSolution() < 1:
                raise GeometryError("distance computation failed")
            value = 0.0 if calc.InnerSolution() else float(calc.Value())
            if value < best:
                p = calc.PointOnShape1(1)
                best, point = value, (p.X(), p.Y(), p.Z())
    if not np.isfinite(best):
        raise GeometryError("distance is not finite")
    return best, point


def section_area(shape: Shape, axis: str, value: float, window=None) -> float:
    """Area of the planar cut normal to axis at coordinate value.

    window = (min corner, max corner): only the part of the cut inside that box, sideways."""
    index = "xyz".index(axis)
    solids = raw_solids(shape)
    if not solids:
        raise GeometryError("section of a shape without solids")
    total = 0.0
    for solid in solids:
        lo, hi = _bounds(solid)
        if value < lo[index] or value > hi[index]:
            continue
        origin, normal = [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]
        origin[index], normal[index] = value, 1.0
        plane = gp_Pln(gp_Pnt(*origin), gp_Dir(*normal))
        reach = 2 * float(np.abs(np.concatenate([lo, hi])).max()) + 10
        if window is None:
            face = BRepBuilderAPI_MakeFace(plane, -reach, reach, -reach, reach).Face()
        else:
            u, v = [k for k in range(3) if k != index]
            corners = []
            for a, b in ((0, 0), (1, 0), (1, 1), (0, 1)):
                p = [0.0, 0.0, 0.0]
                p[index], p[u], p[v] = value, window[a][u], window[b][v]
                corners.append(tuple(p))
            face = Face(Wire.make_polygon(corners, close=True)).wrapped
        cut = boolean(BRepAlgoAPI_Common, solid, face, "section")
        for f in _explore(cut, TopAbs_FACE):
            props = GProp_GProps()
            BRepGProp.SurfaceProperties_s(f, props)
            total += float(props.Mass())
    if not np.isfinite(total) or total < 0:
        raise GeometryError(f"section area {total} is not usable")
    return total


def translated(shape: Shape, offset: Vec) -> Shape:
    return shape.moved(Location(tuple(float(v) for v in offset)))


def to_mesh(shape: Shape, linear: float = 0.05, angular: float = 0.2) -> trimesh.Trimesh:
    """Watertight, outward-oriented triangle mesh with merged vertices.

    The kernel sometimes fails on a face, or leaves cracks between faces, of a sound solid at one
    tolerance but not at another, so other tolerances are tried before the part is blamed. Where
    two curves run nearly tangent, distinct nodes can be closer than the usual weld distance, so
    smaller ones follow.
    """
    first = None
    steps = ((linear, angular), (0.02, 0.15), (0.01, 0.1), (0.005, 0.1), (0.003, 0.05))
    steps = [s for s in steps if s[0] <= linear]
    for weld, (lin, ang) in [(1e-5, s) for s in steps] + [(w, s) for s in steps for w in (1e-6, 1e-7)]:
        try:
            return _mesh(shape, lin, ang, weld)
        except MeshingError as exc:
            first = first or exc
    raise first


def _mesh(shape: Shape, linear: float, angular: float, weld: float = 1e-5) -> trimesh.Trimesh:
    raw = BRepBuilderAPI_Copy(shape.wrapped, True, False).Shape()
    BRepMesh_IncrementalMesh(raw, linear, False, angular, False)
    vertices: list = []
    faces: list = []
    for item in _explore(raw, TopAbs_FACE):
        face = TopoDS.Face(item)
        loc = TopLoc_Location()
        tri = BRep_Tool.Triangulation_s(face, loc)
        if tri is None:
            raise MeshingError("a face could not be triangulated")
        trsf = loc.Transformation()
        base = len(vertices)
        for i in range(1, tri.NbNodes() + 1):
            p = tri.Node(i).Transformed(trsf)
            vertices.append((p.X(), p.Y(), p.Z()))
        flip = face.Orientation() == TopAbs_REVERSED
        for i in range(1, tri.NbTriangles() + 1):
            t = tri.Triangle(i)
            a, b, c = t.Value(1), t.Value(2), t.Value(3)
            if flip:
                b, c = c, b
            faces.append((base + a - 1, base + b - 1, base + c - 1))
    if not faces:
        raise MeshingError("meshing produced no triangles")
    v = np.array(vertices, float)
    f = np.array(faces, np.int64)
    # Weld nodes closer than `weld` (shared edges are discretised once per face).
    pairs = cKDTree(v).query_pairs(weld, output_type="ndarray")
    graph = coo_matrix((np.ones(len(pairs)), (pairs[:, 0], pairs[:, 1])), shape=(len(v), len(v)))
    _, labels = connected_components(graph, directed=False)
    _, first = np.unique(labels, return_index=True)
    v, f = v[first], labels[f]
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])]
    mesh = trimesh.Trimesh(v, f, process=False)
    if not mesh.is_watertight or not mesh.is_winding_consistent:
        raise MeshingError("mesh is not watertight (open or non-manifold edges)")
    if not mesh.volume > 0:
        raise MeshingError("mesh is inside-out")
    return mesh


def wall_rays(
    mesh: trimesh.Trimesh, samples: int, seed: int = 0, with_area: bool = False, opposed: float = -0.7
) -> tuple[np.ndarray, ...]:
    """All opposed-wall hits as (start points, hit points, distances[, surface area each stands
    for: its triangle's area shared equally among the rays shot from that triangle]).

    Two walls are opposed when the dot product of their outward normals is below `opposed`."""
    eps = 1e-4
    normals, areas = mesh.face_normals, mesh.area_faces
    # Slivers (seams, tangent joints) have meaningless normals: neither shoot from nor count them.
    edges = np.linalg.norm(mesh.triangles - np.roll(mesh.triangles, 1, axis=1), axis=2).max(axis=1)
    usable = 2 * areas > 0.01 * edges  # shortest altitude above 0.01 mm
    good = np.flatnonzero(usable)
    points = [mesh.triangles_center[good]]
    index = [good]
    if samples > 0:
        p, i = trimesh.sample.sample_surface(mesh, samples, seed=seed)
        keep = usable[i]
        points.append(np.asarray(p)[keep])
        index.append(np.asarray(i)[keep])
    points, index = np.vstack(points), np.concatenate(index)
    shots = np.bincount(index, minlength=len(areas))
    share = areas[index] / shots[index]
    directions = -normals[index]
    origins = points + directions * eps
    hit = np.asarray(mesh.ray.intersects_first(origins, directions))
    ok = (hit >= 0) & (hit != index) & usable[hit]
    ok[ok] = np.einsum("ij,ij->i", normals[index[ok]], normals[hit[ok]]) < opposed
    points, origins, directions, hit, share = points[ok], origins[ok], directions[ok], hit[ok], share[ok]
    n_hit = normals[hit]
    t = np.einsum("ij,ij->i", mesh.triangles[hit][:, 0] - origins, n_hit) / np.einsum(
        "ij,ij->i", directions, n_hit
    )
    distance = t + eps
    keep = ~(distance <= 1e-4)  # keep NaN so that it fails the check
    found = points[keep], (origins + directions * t[:, None])[keep], distance[keep]
    return (*found, share[keep]) if with_area else found


def thinnest_wall(
    mesh: trimesh.Trimesh, samples: int, seed: int = 0, min_area: float = 0.0
) -> tuple[float, Vec | None]:
    """Smallest opposed-wall ray distance (see MinWallCheck) and its location.

    With min_area, the smallest distance t such that at least min_area mm^2 of surface has walls
    of t or less: slivers left where bores blend together are smaller than that.

    Samples are area-weighted PLUS at least one per triangle group so small thin features are
    not missed. Deterministic for a given seed. Returns (inf, None) if nothing qualifies."""
    # Faces that meet at more than 30 degrees form an edge, not a wall.
    points, _, distance, area = wall_rays(mesh, samples, seed, with_area=True, opposed=-0.87)
    if not len(distance):
        return float("inf"), None
    i = int(np.argmin(distance))  # argmin returns the first NaN if any
    if min_area > 0 and not np.isnan(distance[i]):
        order = np.argsort(distance, kind="stable")
        enough = np.flatnonzero(np.cumsum(area[order]) >= min_area)
        if not len(enough):
            return float("inf"), None
        i = int(order[enough[0]])
    return float(distance[i]), tuple(float(x) for x in points[i])


def rays_hit(meshes: list[trimesh.Trimesh], origins: np.ndarray, directions: np.ndarray) -> np.ndarray:
    """Boolean per ray: hits any mesh."""
    origins, directions = np.asarray(origins, float), np.asarray(directions, float)
    result = np.zeros(len(origins), bool)
    for mesh in meshes:
        todo = np.flatnonzero(~result)
        if not len(todo):
            break
        result[todo] = mesh.ray.intersects_any(origins[todo], directions[todo])
    return result


def voxelize(mesh: trimesh.Trimesh, axes: list[np.ndarray], carve: bool = False) -> np.ndarray:
    """Inside/outside at the grid points axes[0] x axes[1] x axes[2], by ray parity along z.

    Each axis is uniformly spaced and increasing. The caller keeps the grid off mesh faces and
    edges. Raises GeometryError if a column crosses the surface an odd number of times.

    With `carve`, a gap too narrow to contain a grid point still counts: wherever the grid line
    between two neighbouring inside points leaves the body and comes back, the first of the two is
    marked as empty. A slit of any width and direction then separates what it separates."""
    crossings = _crossings(mesh.vertices, mesh.faces, axes)
    below = np.cumsum(crossings, axis=2)
    if np.any(below[:, :, -1] % 2):
        raise GeometryError("voxelisation: a ray crossed the surface an odd number of times")
    inside = (below[:, :, :-1] % 2).astype(bool)
    if not carve:
        return inside
    keep = inside.copy()
    for k in range(3):
        order = [(k + 1) % 3, (k + 2) % 3, k]  # cyclic, so triangles keep their orientation
        found = crossings if k == 2 else _crossings(
            mesh.vertices[:, order], mesh.faces, [axes[a] for a in order]
        )
        line = np.transpose(inside, order)
        gap = line[:, :, :-1] & line[:, :, 1:] & (found[:, :, 1:-1] >= 2)
        np.transpose(keep, order)[:, :, :-1][gap] = False
    return keep


def _crossings(vertices: np.ndarray, faces: np.ndarray, axes: list[np.ndarray]) -> np.ndarray:
    """How often the grid line through (axes[0][i], axes[1][j]) crosses the surface between the
    points k - 1 and k of axes[2]; the last axis has one more entry than axes[2]."""
    i, j, z = line_hits(vertices, faces, axes[0], axes[1])
    crossings = np.zeros((len(axes[0]), len(axes[1]), len(axes[2]) + 1), np.int32)
    np.add.at(crossings, (i, j, np.searchsorted(axes[2], z)), 1)
    return crossings


def line_hits(
    vertices: np.ndarray, faces: np.ndarray, xs: np.ndarray, ys: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Every crossing (i, j, z) of the lines parallel to z through (xs[i], ys[j])."""
    tri = vertices[faces]
    first, count = [], []
    for k, grid in enumerate((xs, ys)):
        lo = np.searchsorted(grid, tri[:, :, k].min(axis=1), side="left")
        hi = np.searchsorted(grid, tri[:, :, k].max(axis=1), side="right")
        first.append(lo)
        count.append(hi - lo)
    per_triangle = count[0] * count[1]
    t = np.repeat(np.arange(len(tri)), per_triangle)
    local = np.arange(per_triangle.sum()) - np.repeat(np.cumsum(per_triangle) - per_triangle, per_triangle)
    i = first[0][t] + local // count[1][t]
    j = first[1][t] + local % count[1][t]
    ids = faces[t]
    point = np.column_stack([xs[i], ys[j]])
    xy = vertices[:, :2]
    a, b, c = tri[t, 0], tri[t, 1], tri[t, 2]
    e1, e2 = b - a, c - a
    det = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]
    hit = np.abs(det) > 1e-12
    weights = []
    for k in range(3):
        p, q = ids[:, (k + 1) % 3], ids[:, (k + 2) % 3]
        # Both triangles on an edge must compute the identical number: order by vertex index.
        low, high = xy[np.minimum(p, q)], xy[np.maximum(p, q)]
        d = high - low
        side = d[:, 0] * (point[:, 1] - low[:, 1]) - d[:, 1] * (point[:, 0] - low[:, 0])
        # A point exactly on the edge is treated as nudged by (e, e^2), so one side owns it.
        sign = np.sign(side)
        sign = np.where(sign == 0, -np.sign(d[:, 1]), sign)
        sign = np.where(sign == 0, np.sign(d[:, 0]), sign)
        flip = np.where(p < q, 1.0, -1.0)
        hit &= sign * flip == np.sign(det)
        weights.append(side * flip)
    i, j = i[hit], j[hit]
    with np.errstate(divide="ignore", invalid="ignore"):
        z = sum(w[hit] * tri[t[hit], k, 2] for k, w in enumerate(weights)) / det[hit]
    return i, j, z


def narrow_gaps(
    mesh: trimesh.Trimesh, limit: float, samples: int, run: float, seed: int = 0
) -> tuple[float, float, Vec | None]:
    """Empty space narrower than `limit` between two facing surfaces of one body.

    Rays leave the surface square to it; one counts when it meets a face turned back towards it
    (within 45 degrees) closer than `limit`. Two surfaces that run together would meet about
    gap / sin(angle between them) away: if that is less than `run` mm the place is a corner or the
    cusp beside a tangent cylinder, not a slit. Returns (surface area in slits, narrowest, where).
    """
    normals, areas = mesh.face_normals, mesh.area_faces
    edges = np.linalg.norm(mesh.triangles - np.roll(mesh.triangles, 1, axis=1), axis=2).max(axis=1)
    usable = areas > 1e-9 * edges  # only truly degenerate triangles have no normal
    good = np.flatnonzero(usable)
    p, i = trimesh.sample.sample_surface(mesh, samples, seed=seed)
    i = np.asarray(i)
    points = np.vstack([mesh.triangles_center[good], np.asarray(p)[usable[i]]])
    index = np.concatenate([good, i[usable[i]]])
    share = areas[index] / np.bincount(index, minlength=len(areas))[index]
    eps = 1e-5
    origins = points + normals[index] * eps
    hit = np.asarray(mesh.ray.intersects_first(origins, normals[index]))
    ok = (hit >= 0) & (hit != index)
    origins, index, hit, share, points = origins[ok], index[ok], hit[ok], share[ok], points[ok]
    n, m = normals[index], normals[hit]
    dot = np.einsum("ij,ij->i", n, m)
    with np.errstate(divide="ignore", invalid="ignore"):
        gap = np.einsum("ij,ij->i", mesh.triangles[hit][:, 0] - origins, m) / dot + eps
        apex = gap / np.sqrt(np.clip(1 - dot**2, 0, 1))
    bad = (dot < -0.7) & (gap < limit) & ~(apex < run)
    if not bad.any():
        return 0.0, float("inf"), None
    at = np.flatnonzero(bad)[int(np.argmin(gap[bad]))]
    return float(share[bad].sum()), float(gap[at]), tuple(float(x) for x in points[at])
