"""Tools for truth scripts: triangle meshes, mesh booleans (manifold3d) and voxels.

Deliberately shares no code with src/cadbench. Only STEP import and tessellation come from
the CAD kernel. Resolution limits are stated where they matter.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import manifold3d as m3
import numpy as np
import trimesh
from build123d import import_brep, import_step
from scipy import ndimage as ndi
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components, maximum_flow


@dataclass
class Verdict:
    reasons: list[str] = field(default_factory=list)
    m: dict[str, float] = field(default_factory=dict)

    def need(self, cond: bool, why: str) -> bool:
        if not cond:
            self.reasons.append(why)
        return bool(cond)


@dataclass
class Body:
    mesh: trimesh.Trimesh
    man: m3.Manifold
    pieces: int


def load(path: str) -> Body:
    """Raises ValueError when the shape is not a closed solid.

    Meshing can leave cracks in a sound solid at one tolerance and not at a finer one, so an open
    mesh is tried again before the part is blamed."""
    why = "surface is not closed"
    for linear, angular in ((0.03, 0.15), (0.02, 0.15), (0.01, 0.1), (0.005, 0.1), (0.003, 0.05)):
        mesh = _tessellate(path, linear, angular)
        if not mesh.is_watertight or not mesh.is_winding_consistent:
            continue
        if mesh.volume < 0:
            mesh.invert()
        try:
            man = m3.Manifold(m3.Mesh(np.asarray(mesh.vertices, np.float32), np.asarray(mesh.faces, np.uint32)))
            status = man.status()
        except Exception as e:  # some versions raise, others return a status
            man, status = None, e
        if man is not None and status == m3.Error.NoError and man.volume() > 0:
            break
        why = f"mesh is not a valid solid ({status})"
    else:
        raise ValueError(why)
    # Union with itself resolves bodies that overlap or touch, so pieces means loose pieces.
    pieces = sum(1 for p in man.decompose() if p.volume() > 0)
    return Body(mesh, man, pieces)


def _tessellate(path: str, linear: float, angular: float) -> trimesh.Trimesh:
    reader = import_brep if Path(path).suffix.lower() == ".brep" else import_step
    verts, faces, n = [], [], 0
    for solid in reader(path).solids():
        v, f = solid.tessellate(linear, angular)
        verts += [(p.X, p.Y, p.Z) for p in v]
        faces += [tuple(i + n for i in t) for t in f]
        n = len(verts)
    if not faces:
        raise ValueError("no solid geometry")
    mesh = trimesh.Trimesh(np.array(verts), np.array(faces), process=False)
    mesh.merge_vertices(digits_vertex=5)
    mesh.update_faces(mesh.nondegenerate_faces(height=1e-9))
    mesh.remove_unreferenced_vertices()
    return mesh


# ---------------------------------------------------------------- shapes and overlaps
def cyl(start, end, d, n=96) -> m3.Manifold:
    s, e = np.array(start, float), np.array(end, float)
    L = np.linalg.norm(e - s)
    r = d / 2 / np.cos(np.pi / n)  # circumscribed: never smaller than the true cylinder
    T = trimesh.geometry.align_vectors([0, 0, 1], (e - s) / L)
    T[:3, 3] = s
    return m3.Manifold.cylinder(L, r, r, n).transform(T[:3, :])


def box(lo, hi) -> m3.Manifold:
    lo, hi = np.array(lo, float), np.array(hi, float)
    return m3.Manifold.cube(tuple(hi - lo)).translate(tuple(lo))


def hit(a: m3.Manifold, b: m3.Manifold) -> float:
    return max(0.0, (a ^ b).volume())


def outside(mesh, lo, hi) -> float:
    """How far the mesh sticks out of the allowed box."""
    b = mesh.bounds
    return float(max((np.array(lo) - b[0]).max(), (b[1] - np.array(hi)).max(), 0))


# ---------------------------------------------------------------- rays
def cast(mesh, origins, direction) -> np.ndarray:
    """Distance to the first hit for each origin (inf if none)."""
    o = np.asarray(origins, float)
    d = np.tile(np.asarray(direction, float), (len(o), 1))
    loc, ray, _ = mesh.ray.intersects_location(o, d, multiple_hits=False)
    out = np.full(len(o), np.inf)
    out[ray] = np.linalg.norm(loc - o[ray], axis=1)
    return out


def ring_points(center, normal, radii, n=48) -> np.ndarray:
    T = trimesh.geometry.align_vectors([0, 0, 1], normal)[:3, :3]
    a = np.linspace(0, 2 * np.pi, n, endpoint=False) + 0.013
    p = np.concatenate([np.c_[r * np.cos(a), r * np.sin(a), 0 * a] for r in radii])
    return p @ T.T + np.array(center, float)


def flat_height(mesh, center, normal, radii, far) -> tuple[float, float]:
    """Look back along -normal from `far` mm away. Returns (median height, spread) of the
    surface above `center`. A flat seat has a spread near 0; spread is inf if a ray misses."""
    n = np.array(normal, float)
    d = cast(mesh, ring_points(np.array(center, float) + n * far, n, radii), -n)
    if not np.isfinite(d).all():
        return float("nan"), float("inf")
    h = far - d
    return float(np.median(h)), float(h.max() - h.min())


# ---------------------------------------------------------------- voxels
@dataclass
class Grid:
    lo: np.ndarray
    h: float
    solid: np.ndarray  # bool [x, y, z]

    def index(self, p) -> tuple[int, int, int]:
        return tuple(((np.array(p, float) - self.lo) / self.h).astype(int))

    def centres(self, axis) -> np.ndarray:
        return self.lo[axis] + (np.arange(self.solid.shape[axis]) + 0.5) * self.h


def voxels(mesh, lo, hi, h) -> Grid:
    """Voxel centres inside the mesh, by even-odd ray crossing along z."""
    lo, hi = np.array(lo, float), np.array(hi, float)
    shape = np.round((hi - lo) / h).astype(int)
    xs = lo[0] + (np.arange(shape[0]) + 0.5) * h + 1.7e-4  # nudge off mesh edges
    ys = lo[1] + (np.arange(shape[1]) + 0.5) * h + 2.3e-4
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    z0 = min(lo[2], mesh.bounds[0][2]) - 1.0
    o = np.c_[X.ravel(), Y.ravel(), np.full(X.size, z0)]
    o0 = o.copy()
    delta = np.zeros((X.size, shape[2] + 1), np.int16)
    todo, rng = np.arange(X.size), np.random.default_rng(0)
    for attempt in range(12):
        loc, ray, tri = mesh.ray.intersects_location(o[todo], np.tile([0.0, 0, 1], (len(todo), 1)), multiple_hits=True)
        # Signed crossings: entering faces look down (-1), leaving faces look up (+1).
        sign = np.sign(mesh.face_normals[tri][:, 2]).astype(np.int16)
        k = np.clip(np.ceil((loc[:, 2] - lo[2]) / h - 0.5).astype(int), 0, shape[2])
        delta[todo] = 0
        np.add.at(delta, (todo[ray], k), -sign)
        # A ray that clips a triangle edge can count it twice or not at all. Entries and exits
        # must balance and never go negative; otherwise shoot that column again, slightly moved.
        run = np.cumsum(delta[todo], axis=1)
        todo = todo[(run[:, -1] != 0) | (run.min(axis=1) < 0)]
        if not len(todo):
            break
        # Move a little further each time: needle-thin triangles, whose normals mean nothing, can
        # run along a column's path for a while.
        o[todo, :2] = o0[todo, :2] + rng.uniform(-1, 1, (len(todo), 2)) * h * 0.04 * (attempt + 1)
    else:
        raise RuntimeError(f"{len(todo)} voxel columns could not be resolved")
    inside = np.cumsum(delta, axis=1)[:, :-1] > 0
    return Grid(lo, h, inside.reshape(tuple(shape)))


def thin_spots(g: Grid, mesh, limit: float) -> tuple[float, int, list[float] | None]:
    """Walls thinner than `limit`: (thinnest value, number of confirmed samples, where).

    1. Candidates: voxels where the distance transform peaks (roughly) below limit / 2, i.e.
       the middle of something thin. Loose on purpose, so it also picks up some wedges.
    2. Each candidate is measured on the mesh: a line through it, square to the nearest
       surface, gives the real thickness. It counts only if the two faces are within 30
       degrees of parallel, so sharp edges and blends are not called walls.
    """
    pad = np.pad(g.solid, 1)
    dist = ndi.distance_transform_edt(pad)[1:-1, 1:-1, 1:-1].astype(np.float32) * g.h
    r = max(1, int(np.ceil(0.75 * limit / g.h)))
    peak = ndi.maximum_filter(dist, size=2 * r + 1)
    # distance reads up to one voxel high, so widen the net by that much
    cand = np.argwhere(g.solid & (2 * dist < limit + g.h) & (dist >= peak - 0.25 * r * g.h))
    if not len(cand):
        return float("inf"), 0, None
    if len(cand) > 3000:
        cand = cand[np.random.default_rng(0).choice(len(cand), 3000, replace=False)]
    p = g.lo + (cand + 0.5) * g.h
    _, d, tri = trimesh.proximity.closest_point(mesh, p)
    n = mesh.face_normals[tri]  # outward normal of the nearest face
    origins, back = p + n * (d[:, None] - 1e-3), -n
    loc, ray, far = mesh.ray.intersects_location(origins, back, multiple_hits=False)
    thick = np.linalg.norm(loc - origins[ray], axis=1) + 1e-3
    parallel = np.einsum("ij,ij->i", mesh.face_normals[far], n[ray]) < -np.cos(np.radians(30))
    bad = parallel & (thick < limit) & (thick > 0.01)
    if not bad.any():
        return float("inf"), 0, None
    i = np.flatnonzero(bad)[thick[bad].argmin()]
    return float(thick[i]), int(bad.sum()), p[ray[i]].round(1).tolist()


# ---------------------------------------------------------------- features smaller than a voxel (version 3)
def crossings(g: Grid, mesh) -> list[np.ndarray]:
    """For each axis, whether the surface passes between voxel centre k and k + 1 (last index
    dropped). Between two solid centres that means a slit, between two empty ones a membrane."""
    out, n = [], g.solid.shape
    for ax in range(3):
        o = [i for i in range(3) if i != ax]
        c = [g.centres(o[0]) + 1.7e-4, g.centres(o[1]) + 2.3e-4]
        A, B = np.meshgrid(*c, indexing="ij")
        p = np.zeros((A.size, 3))
        p[:, o[0]], p[:, o[1]], p[:, ax] = A.ravel(), B.ravel(), min(g.lo[ax], mesh.bounds[0][ax]) - 1
        d = np.zeros((A.size, 3)); d[:, ax] = 1
        loc, ray, _ = mesh.ray.intersects_location(p, d, multiple_hits=True)
        k = np.floor((loc[:, ax] - g.lo[ax]) / g.h - 0.5).astype(int)
        ok = (k >= 0) & (k < n[ax] - 1)
        flag = np.zeros((A.size, n[ax] - 1), bool)
        flag[ray[ok], k[ok]] = True
        out.append(np.moveaxis(flag.reshape(n[o[0]], n[o[1]], n[ax] - 1), 2, ax))
    return out


def touching(mask: np.ndarray, cross: list[np.ndarray]) -> np.ndarray:
    """Voxels of `mask` on either side of a surface that runs between two voxels of `mask`."""
    out = np.zeros_like(mask)
    for ax in range(3):
        m, t = np.moveaxis(mask, ax, 0), np.moveaxis(out, ax, 0)
        c = np.moveaxis(cross[ax], ax, 0) & m[:-1] & m[1:]
        t[:-1] |= c
        t[1:] |= c
    return out


def links(mask: np.ndarray, cross: list[np.ndarray]) -> tuple[np.ndarray, np.ndarray]:
    """Index pairs of neighbouring voxels of `mask` with no surface between them."""
    ids = np.arange(mask.size).reshape(mask.shape)
    A, B = [], []
    for ax in range(3):
        i, m = np.moveaxis(ids, ax, 0), np.moveaxis(mask, ax, 0)
        ok = m[:-1] & m[1:] & ~np.moveaxis(cross[ax], ax, 0)
        A.append(i[:-1][ok]); B.append(i[1:][ok])
    return np.concatenate(A), np.concatenate(B)


def regions(mask: np.ndarray, cross: list[np.ndarray]) -> np.ndarray:
    """Like ndimage.label, but a surface between two voxels separates them. 0 = not in mask."""
    a, b = links(mask, cross)
    _, lab = connected_components(coo_matrix((np.ones(len(a), np.int8), (a, b)), shape=(mask.size,) * 2), directed=False)
    return np.where(mask, lab.reshape(mask.shape) + 1, 0)


def skins(man: m3.Manifold) -> tuple[trimesh.Trimesh, np.ndarray]:
    """The body's surface and, per triangle, which connected sheet of surface it belongs to. A
    sealed cavity has its own sheet; the smallest hole to the outside makes it one with the rest."""
    raw = man.to_mesh()
    mesh = trimesh.Trimesh(np.asarray(raw.vert_properties)[:, :3], np.asarray(raw.tri_verts), process=False)
    # Shared corners come out as separate copies along some edges; the library lists which to join.
    into = np.arange(len(mesh.vertices))
    into[np.asarray(raw.merge_from_vert, int)] = np.asarray(raw.merge_to_vert, int)
    f = into[mesh.faces]
    a, b = np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]]
    _, lab = connected_components(coo_matrix((np.ones(len(a), np.int8), (a, b)), shape=(len(into),) * 2), directed=False)
    return mesh, lab[f[:, 0]]


def slit_area(mesh, limit=0.7, lines=150_000) -> float:
    """Rough surface area (mm^2) that faces another part of the same body across a gap narrower
    than `limit`, both faces within 20 degrees of parallel. Random lines through the body: a
    surface of area A is crossed in proportion to A, whatever its shape or direction."""
    rng = np.random.default_rng(1)
    lo, hi = mesh.bounds
    mid, R = (lo + hi) / 2, float(np.linalg.norm(hi - lo)) / 2 + 1
    d = rng.normal(size=(lines, 3)); d /= np.linalg.norm(d, axis=1)[:, None]
    u = np.cross(d, rng.normal(size=(lines, 3))); u /= np.linalg.norm(u, axis=1)[:, None]
    p = mid + u * (R * np.sqrt(rng.random(lines)))[:, None] - d * R * 1.5
    loc, ray, tri = mesh.ray.intersects_location(p, d, multiple_hits=True)
    t = np.einsum("ij,ij->i", loc - p[ray], d[ray])
    order = np.lexsort((t, ray)); ray, tri, t = ray[order], tri[order], t[order]
    n = mesh.face_normals[tri]
    cos = np.einsum("ij,ij->i", n, d[ray])
    pair = (ray[:-1] == ray[1:]) & (cos[:-1] > 0) & (cos[1:] < 0)
    pair &= np.einsum("ij,ij->i", n[:-1], n[1:]) < -np.cos(np.radians(20))
    width = (t[1:] - t[:-1]) * cos[:-1]
    found = pair & (width < limit)
    return float(2 * found.sum() * 2 * np.pi * R**2 / lines)


def load_area(g: Grid, cross, sources: np.ndarray, sinks: np.ndarray, z_lo: float, z_hi: float) -> float:
    """Max flow (mm^2) through solid voxels between the planes z_lo and z_hi. Nothing flows
    across a surface that runs between two voxels, so a slit of any width counts."""
    z = g.centres(2)
    up, dn = z > z_hi, z < z_lo
    node = np.full(g.solid.shape, -1, np.int64)

    def ends(mask, seeds):
        part = g.solid & mask[None, None, :]
        lab = regions(part, cross)
        return np.isin(lab, np.setdiff1d(np.unique(lab[seeds & part]), [0]))

    node[ends(up, sources)] = 0
    node[ends(dn, sinks)] = 1
    mid = g.solid & ~up[None, None, :] & ~dn[None, None, :]
    node[mid] = np.arange(mid.sum()) + 2
    n = int(mid.sum()) + 2
    a, b = (node.ravel()[i] for i in links(g.solid, cross))
    ok = (a >= 0) & (b >= 0) & (a != b)
    a, b = a[ok], b[ok]
    r, c = np.r_[a, b], np.r_[b, a]
    if not len(r):
        return 0.0
    w = coo_matrix((np.ones(len(r), np.int32), (r, c)), shape=(n, n)).tocsr()
    return float(maximum_flow(w, 0, 1).flow_value * g.h**2)


# ---------------------------------------------------------------- stiffness (version 2)
def _hex_stiffness(h: float, E: float, nu: float) -> np.ndarray:
    """24 x 24 stiffness of a cube element, 2 x 2 x 2 Gauss points. Node order: corners in ijk."""
    c = np.array([(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)], float) * 2 - 1
    lam, mu = E * nu / ((1 + nu) * (1 - 2 * nu)), E / (2 * (1 + nu))
    D = np.diag([2 * mu] * 3 + [mu] * 3) + 0.0
    D[:3, :3] += lam
    K = np.zeros((24, 24))
    for q in c / np.sqrt(3):
        f = 1 + c * q
        dN = np.stack([c[:, 0] * f[:, 1] * f[:, 2], c[:, 1] * f[:, 0] * f[:, 2], c[:, 2] * f[:, 0] * f[:, 1]]) / 8 * (2 / h)
        B = np.zeros((6, 24))
        for a, (p, q2) in enumerate([(0, 0), (1, 1), (2, 2)]):
            B[a, p::3] = dN[p]
        for a, (p, q2) in enumerate([(0, 1), (1, 2), (0, 2)], 3):
            B[a, p::3], B[a, q2::3] = dN[q2], dN[p]
        K += B.T @ D @ B * (h / 2) ** 3
    return K


def deflections(g: Grid, clamp, loads: dict, force: float, E: float, nu: float) -> dict[str, float]:
    """Deflection (mm) of each load patch along each axis. `clamp` and `loads` are functions of
    node coordinates (n x 3) returning a bool mask. Returns inf when a patch is not held."""
    import pyamg
    from scipy.sparse.linalg import cg

    lab, _ = ndi.label(g.solid)
    cells = np.argwhere(g.solid)
    dims = np.array(g.solid.shape) + 1
    corner = np.array([(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)])
    conn = np.ravel_multi_index((cells[:, None, :] + corner[None]).transpose(2, 0, 1), dims)
    used, conn = np.unique(conn, return_inverse=True)
    conn = conn.reshape(-1, 8)
    xyz = g.lo + np.stack(np.unravel_index(used, dims), 1) * g.h
    fixed = clamp(xyz)
    held = np.unique(lab[tuple(cells.T)][fixed[conn].any(1)])
    keep = np.isin(lab[tuple(cells.T)], held)
    live = np.zeros(len(used), bool)
    live[conn[keep].ravel()] = True
    free = live & ~fixed
    dof = (conn[keep][:, :, None] * 3 + np.arange(3)).reshape(-1, 24)
    Ke = _hex_stiffness(g.h, E, nu)
    n = 3 * len(used)
    K = coo_matrix((np.tile(Ke.ravel(), len(dof)), (np.repeat(dof, 24, 1).ravel(), np.tile(dof, (1, 24)).ravel())), shape=(n, n)).tocsr()
    idx = np.flatnonzero(np.repeat(free, 3))
    K = K[idx][:, idx]
    p = xyz[free] - xyz[free].mean(0)
    R = np.zeros((3 * len(p), 6))
    for a in range(3):
        R[a::3, a] = 1
    R[0::3, 3], R[1::3, 3] = -p[:, 1], p[:, 0]
    R[1::3, 4], R[2::3, 4] = -p[:, 2], p[:, 1]
    R[0::3, 5], R[2::3, 5] = p[:, 2], -p[:, 0]
    M = pyamg.smoothed_aggregation_solver(K.tobsr((3, 3)), B=R, max_coarse=300).aspreconditioner()
    pos = np.full(len(used), -1)
    pos[free] = np.arange(free.sum())
    out = {}
    for name, where in loads.items():
        patch = np.flatnonzero(where(xyz))
        for a, ax in enumerate("xyz"):
            if not len(patch) or (pos[patch] < 0).any():
                out[f"{name} {ax}"] = float("inf")
                continue
            rhs = np.zeros(K.shape[0])
            rhs[pos[patch] * 3 + a] = force / len(patch)
            u, info = cg(K, rhs, rtol=1e-5, maxiter=3000, M=M)
            if info:
                raise RuntimeError("deflection solve did not converge")
            out[f"{name} {ax}"] = float(u[pos[patch] * 3 + a].mean())
    return out
