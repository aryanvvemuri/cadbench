"""Hardened contract: one function per check type, exact B-rep tests where possible.

Each check returns (passed, metric or None, diagnostic fields or None).
"""

from __future__ import annotations

import math

import numpy as np
import pyamg
import trimesh
from build123d import Shape, Solid
from nanocct.BRepAlgoAPI import BRepAlgoAPI_Cut
from nanocct.BRepClass3d import BRepClass3d_SolidClassifier
from nanocct.gp import gp_Pnt
from nanocct.TopAbs import TopAbs_IN
from scipy import ndimage
from scipy.sparse import bsr_matrix, coo_matrix
from scipy.sparse.csgraph import breadth_first_order, maximum_flow
from scipy.sparse.linalg import cg
from scipy.spatial import cKDTree

from .. import geometry as g
from ..schemas import Box, Cylinder, Diagnostic, HardenedContract, Report, Tube

Result = tuple[bool, float | None, dict | None]

EMPTY_BORE_TOL = 0.01  # mm^3 of material tolerated inside a bore that must be empty
SEAT_BAND = 0.15  # mm either side of the seat face that is not judged
SEAT_REFERENCE = 2.0  # mm: longest length of tube that stray material above a seat is averaged over
CLEAR_COLUMN_TOL = 0.5  # mm^3 tolerated in the column above a seat
CG_TOL = 1e-6  # relative residual of the stiffness solve
MAX_ELEMENTS = 600_000


class _Missing(Exception):
    pass


def _fmt(p) -> str:
    return "(" + ", ".join(f"{float(v):.1f}" for v in p) + ")"


def _at(p) -> str:
    return "" if p is None else f" at {_fmt(p)}"


def _number(v):
    return float(v) if isinstance(v, (int, float, np.number)) else v


def _fail(message: str, expected=None, actual=None, delta=None, location=None) -> dict:
    return dict(
        message=message,
        expected=_number(expected),
        actual=_number(actual),
        delta=_number(delta),
        location=None if location is None else tuple(float(v) for v in location),
    )


def _body(bodies: dict[str, Shape], name: str) -> Shape:
    if bodies.get(name) is None:
        raise _Missing(name)
    return bodies[name]


def _steps(lo: float, hi: float, step: float) -> list[float]:
    """lo..hi inclusive."""
    if not step > 0 or not hi >= lo:
        raise ValueError(f"bad range lo={lo} hi={hi} step={step}")
    n = int(math.floor((hi - lo) / step + 1e-9))
    values = [lo + i * step for i in range(n + 1)]
    if hi - values[-1] > 1e-9:
        values.append(hi)
    return values


# ---------------------------------------------------------------- checks
def _solid(c, bodies) -> Result:
    shape = _body(bodies, c.body)
    errors = g.validity_errors(shape)
    if errors:
        return False, None, _fail(f"body '{c.body}' is not a valid solid: " + "; ".join(errors))
    solids = shape.solids()
    if len(solids) != c.count:
        where = tuple(solids[-1].center()) if len(solids) > c.count else None
        return False, float(len(solids)), _fail(
            f"body '{c.body}' has {len(solids)} solids (required {c.count}){_at(where)}",
            c.count, len(solids), len(solids) - c.count, where,
        )
    volume = float(sum(g.signed_volume(s.wrapped) for s in solids))
    low = not volume >= c.min_volume
    high = c.max_volume is not None and not volume <= c.max_volume
    if low or high:
        limit = c.min_volume if low else c.max_volume
        return False, volume, _fail(
            f"body '{c.body}' volume is {volume:.1f} mm^3 (required "
            f"{'>=' if low else '<='} {limit:.1f} mm^3)",
            limit, volume, volume - limit,
        )
    try:
        g.to_mesh(shape)
    except g.GeometryError as exc:
        return False, volume, _fail(f"body '{c.body}' is not watertight: {exc}")
    return True, volume, None


def _envelope(c, bodies) -> Result:
    box = _body(bodies, c.body).bounding_box()
    lo, hi = np.array(tuple(box.min)), np.array(tuple(box.max))
    excess = np.concatenate([np.array(c.min) - lo, hi - np.array(c.max)])
    if not np.all(np.isfinite(excess)):
        raise g.GeometryError("bounding box is not finite")
    worst = int(np.argmax(excess))
    value = max(0.0, float(excess[worst]))
    if value <= c.tol:
        return True, value, None
    axis, low = worst % 3, worst < 3
    actual = lo[axis] if low else hi[axis]
    limit = (c.min if low else c.max)[axis]
    where = (lo + hi) / 2
    where[axis] = actual
    name = "xyz"[axis]
    return False, value, _fail(
        f"body '{c.body}' reaches {name} = {actual:.2f} mm (required {name} "
        f"{'>=' if low else '<='} {limit:.2f} mm){_at(where)}",
        limit, actual, value, where,
    )


def _region_empty(c, bodies) -> Result:
    region = g.make_primitive(c.region)
    total, worst, where = 0.0, 0.0, None
    for name in c.bodies:
        volume, centre = g.overlap(_body(bodies, name), region)
        total += volume
        if volume > worst:
            worst, where = volume, centre
    if total <= c.max_volume:
        return True, total, None
    return False, total, _fail(
        f"keep-out region holds {total:.3g} mm^3 of material from {c.bodies} "
        f"(required empty){_at(where)}",
        c.max_volume, total, total - c.max_volume, where,
    )


def _region_solid(c, bodies) -> Result:
    region = g.make_primitive(c.region)
    volume, _ = g.overlap(_body(bodies, c.body), region)
    fraction = volume / g.primitive_volume(c.region)
    if fraction >= c.min_fraction:
        return True, fraction, None
    where = tuple(region.center())
    return False, fraction, _fail(
        f"required solid region is {100 * fraction:.2f}% filled by '{c.body}' "
        f"(required >= {100 * c.min_fraction:g}%){_at(where)}",
        c.min_fraction, fraction, fraction - c.min_fraction, where,
    )


def _hole(c, bodies) -> Result:
    shape = _body(bodies, c.body)
    start, end = np.array(c.start), np.array(c.end)
    length = float(np.linalg.norm(end - start))
    if not length > 0 or not c.diameter > c.tol >= 0:
        raise ValueError("hole needs a positive length and diameter > tol")
    bore = Cylinder(start=c.start, end=c.end, diameter=c.diameter - c.tol)
    blocked, centre = g.overlap(shape, g.make_primitive(bore))
    if not blocked <= EMPTY_BORE_TOL:
        return False, None, _fail(
            f"hole of diameter {c.diameter:.2f} mm is not clear: {blocked:.2f} mm^3 of material "
            f"inside the {c.diameter - c.tol:.2f} mm bore (required empty){_at(centre)}",
            0.0, blocked, blocked, centre,
        )
    depth = length if c.solid_depth is None else c.solid_depth
    stop = tuple(start + (end - start) / length * depth)
    inner = c.diameter + c.tol
    ring = Tube(
        start=c.start, end=stop, inner_diameter=inner, outer_diameter=inner + 2 * c.ring_width
    )
    volume, _ = g.overlap(shape, g.make_primitive(ring))
    fraction = volume / g.primitive_volume(ring)
    if fraction >= c.min_fraction:
        return True, fraction, None
    where = tuple((start + np.array(stop)) / 2)
    return False, fraction, _fail(
        f"wall around hole is {100 * fraction:.1f}% solid (required >= "
        f"{100 * c.min_fraction:.1f}% of a {c.ring_width:.2f} mm ring from diameter "
        f"{inner:.2f} mm outward, over {depth:.2f} mm depth; hole is oversize, off position or "
        f"thin-walled){_at(where)}",
        c.min_fraction, fraction, fraction - c.min_fraction, where,
    )


def _connected(c, bodies) -> Result:
    solids = _body(bodies, c.body).solids()
    regions = [g.make_primitive(r) for r in c.regions]
    if not solids or not regions:
        raise ValueError("connected check needs a solid body and at least one region")
    best = None  # (regions reached, weakest volume, its region index)
    for solid in solids:
        volumes = [g.overlap(solid, r)[0] for r in regions]
        reached = sum(v >= c.min_volume for v in volumes)
        weakest = int(np.argmin(volumes))
        candidate = (reached, volumes[weakest], weakest)
        if best is None or candidate[:2] > best[:2]:
            best = candidate
    reached, volume, missing = best
    if reached == len(regions):
        return True, float(reached), None
    where = tuple(regions[missing].center())
    return False, float(reached), _fail(
        f"no single solid of '{c.body}' reaches all regions: best solid reaches {reached} of "
        f"{len(regions)}, with {volume:.2f} mm^3 in region {missing} "
        f"(required >= {c.min_volume:.2f} mm^3){_at(where)}",
        len(regions), reached, reached - len(regions), where,
    )


def _section_area(c, bodies) -> Result:
    shape = _body(bodies, c.body)
    axis = "xyz".index(c.axis)
    box = shape.bounding_box()
    window, inside = None, ""
    if c.region is not None:
        # The region limits the flat cut sideways; its extent along the axis is applied below.
        window = (c.region.min, c.region.max)
        inside = f" inside the box {_fmt(c.region.min)} to {_fmt(c.region.max)}"

    def cut(v: float) -> float:
        if c.region is not None:
            if not c.region.min[axis] - 1e-9 <= v <= c.region.max[axis] + 1e-9:
                return 0.0
        return g.section_area(shape, c.axis, v, window)

    eps = 1e-3
    worst, at = math.inf, c.lo
    for value in _steps(c.lo, c.hi, c.step):
        # Look just to each side so a cut lying on a step face cannot borrow that face's area.
        sides = [v for v in (value - eps, value + eps) if c.lo <= v <= c.hi] or [value]
        for v in sides:
            area = cut(v)
            if not area >= worst:
                worst, at = area, value
    if worst >= c.min_area:
        return True, worst, None
    where = np.array(tuple(box.center()))
    if c.region is not None:
        where = (np.array(c.region.min, float) + np.array(c.region.max, float)) / 2
    where[axis] = at
    return False, worst, _fail(
        f"section area normal to {c.axis}{inside} is {worst:.1f} mm^2 at {c.axis} = {at:.2f} "
        f"(required >= {c.min_area:.1f} mm^2 from {c.lo:g} to {c.hi:g}){_at(where)}",
        c.min_area, worst, worst - c.min_area, where,
    )


def _describe(p) -> str:
    if p.kind == "box":
        return f"fixed box {_fmt(p.min)} to {_fmt(p.max)}"
    size = (
        f"diameter {p.diameter:g}" if p.kind == "cylinder"
        else f"diameters {p.inner_diameter:g}/{p.outer_diameter:g}"
    )
    return f"fixed {p.kind} of {size} from {_fmt(p.start)} to {_fmt(p.end)}"


def _insertion(c, bodies) -> Result:
    if isinstance(c.mover, str):
        mover = _body(bodies, c.mover)
    else:
        mover = g.make_primitive(c.mover)
    obstacles = [(f"'{n}'", _body(bodies, n)) for n in c.obstacles]
    obstacles += [(_describe(r), g.make_primitive(r)) for r in c.obstacle_regions]
    direction = np.array(c.direction, float)
    norm = float(np.linalg.norm(direction))
    if not norm > 0 or not obstacles:
        raise ValueError("insertion needs a non-zero direction and an obstacle")
    direction /= norm
    worst, at, where, struck = 0.0, 0.0, None, []
    for t in _steps(0.0, c.travel, c.step):
        moved = g.translated(mover, tuple(direction * t))
        total, centre, hit = 0.0, None, []
        for label, obstacle in obstacles:
            volume, point = g.overlap(moved, obstacle)
            total += volume
            centre = centre or point
            if volume > 0:
                hit.append(label)
        if total > worst:
            worst, at, where, struck = total, t, centre, hit
    if worst <= c.max_overlap:
        return True, worst, None
    label = c.mover if isinstance(c.mover, str) else c.mover.kind
    return False, worst, _fail(
        f"moving '{label}' collides with {' and '.join(struck)}: overlap {worst:.3g} mm^3 at "
        f"{at:.1f} mm of {c.travel:g} mm travel (required <= {c.max_overlap:g} mm^3){_at(where)}",
        c.max_overlap, worst, worst - c.max_overlap, where,
    )


def _blocked(c, bodies) -> Result:
    moved = g.translated(_body(bodies, c.mover), c.offset)
    common = g.common_solids(moved, _body(bodies, c.obstacle))
    total = float(sum(g.signed_volume(s) for s in common))
    move = f"moving '{c.mover}' by {_fmt(c.offset)}"
    if not c.regions:
        if total >= c.min_overlap:
            return True, total, None
        return False, total, _fail(
            f"{move} overlaps '{c.obstacle}' by {total:.2f} mm^3 "
            f"(required >= {c.min_overlap:.2f} mm^3 of collision)",
            c.min_overlap, total, total - c.min_overlap,
        )
    shape = g.compound_of(common) if common else None
    volumes, centres = [], []
    for region in c.regions:
        solid = g.make_primitive(region)
        volumes.append(g.overlap(shape, solid)[0] if shape else 0.0)
        centres.append(tuple(solid.center()))
    short = [i for i, v in enumerate(volumes) if not v >= c.min_overlap]
    if not short:
        return True, min(volumes), None
    i = min(short, key=lambda k: volumes[k])
    listing = ", ".join(f"region {k}{_at(centres[k])}: {volumes[k]:.2f} mm^3" for k in short)
    return False, min(volumes), _fail(
        f"{move} is not blocked by '{c.obstacle}' in {len(short)} of {len(volumes)} regions "
        f"(required >= {c.min_overlap:.2f} mm^3 in each); {listing}",
        c.min_overlap, volumes[i], volumes[i] - c.min_overlap, centres[i],
    )


def _clearance(c, bodies) -> Result:
    distance, point = g.min_distance(_body(bodies, c.a), _body(bodies, c.b))
    if distance >= c.min_gap - 1e-6:
        return True, distance, None
    return False, distance, _fail(
        f"gap between '{c.a}' and '{c.b}' is {distance:.3f} mm "
        f"(required >= {c.min_gap:.3f} mm){_at(point)}",
        c.min_gap, distance, distance - c.min_gap, point,
    )


def _face_grid(region: Box, spacing: float, faces) -> tuple[np.ndarray, np.ndarray]:
    """Ray origins just inside each face of the box, pointing out through that face."""
    if not spacing > 0:
        raise ValueError("spacing must be positive")
    lo, hi = np.array(region.min, float), np.array(region.max, float)
    inset = 1e-3
    origins, directions = [], []
    for axis in range(3):
        u, v = [a for a in range(3) if a != axis]
        grids = []
        for a in (u, v):
            # The odd insets keep rays off the mesh edges that lie on round coordinates.
            first, last = lo[a] + 0.00137, hi[a] - 0.00173
            grids.append(np.linspace(first, last, max(2, math.ceil((last - first) / spacing) + 1)))
        gu, gv = np.meshgrid(*grids, indexing="ij")
        for sign, plane in ((-1, lo[axis] + inset), (1, hi[axis] - inset)):
            if ("+" if sign > 0 else "-") + "xyz"[axis] not in faces:
                continue
            points = np.empty((gu.size, 3))
            points[:, axis], points[:, u], points[:, v] = plane, gu.ravel(), gv.ravel()
            direction = np.zeros(3)
            direction[axis] = sign
            origins.append(points)
            directions.append(np.tile(direction, (gu.size, 1)))
    return np.vstack(origins), np.vstack(directions)


def _enclosed(c, bodies) -> Result:
    meshes = [g.to_mesh(_body(bodies, n)) for n in c.bodies]
    if not c.faces:
        raise ValueError("enclosed check needs at least one face direction")
    origins, directions = _face_grid(c.region, c.spacing, c.faces)
    hit = g.rays_hit(meshes, origins, directions)
    miss = np.flatnonzero(~hit)
    fraction = len(miss) / len(hit)
    if fraction <= c.max_miss_fraction:
        return True, fraction, None
    where, direction = origins[miss[0]], directions[miss[0]]
    axis = int(np.argmax(np.abs(direction)))
    name = ("+" if direction[axis] > 0 else "-") + "xyz"[axis]
    return False, fraction, _fail(
        f"region is not enclosed by {c.bodies}: {len(miss)} of {len(hit)} rays escape "
        f"({100 * fraction:.2f}%, allowed {100 * c.max_miss_fraction:.2f}%), "
        f"first along {name} from {_fmt(where)}",
        c.max_miss_fraction, fraction, fraction - c.max_miss_fraction, where,
    )


def _contains(solid, point) -> bool:
    return BRepClass3d_SolidClassifier(solid, gp_Pnt(*map(float, point)), 1e-6).State() == TopAbs_IN


def _passage(c, bodies) -> Result:
    part = _body(bodies, c.body)
    part_solids = part.solids()
    if not part_solids or not c.ports:
        raise ValueError("passage check needs a solid body and at least one port")
    box = part.bounding_box()
    lo, hi = np.array(tuple(box.min)) - 5, np.array(tuple(box.max)) + 5
    void = g.make_primitive(Box(min=tuple(lo), max=tuple(hi))).wrapped
    box_volume = float(np.prod(hi - lo))
    for solid in part_solids:
        void = g.boolean(BRepAlgoAPI_Cut, void, solid.wrapped, "void")

    ports = []  # (port, centre, unit outward)
    cap_volume = 0.0
    for port in c.ports:
        centre, out = np.array(port.center, float), np.array(port.outward, float)
        out /= np.linalg.norm(out)
        cap = Cylinder(
            start=tuple(centre - 0.1 * out), end=tuple(centre + out), diameter=port.diameter + 4
        )
        cap_volume += g.primitive_volume(cap)
        void = g.boolean(BRepAlgoAPI_Cut, void, g.make_primitive(cap).wrapped, "port cap")
        ports.append((port, centre, out))

    voids = g.raw_solids(void)
    volumes = [g.signed_volume(v) for v in voids]
    expected = box_volume - sum(g.signed_volume(s.wrapped) for s in part_solids)
    slack = max(1.0, 1e-5 * box_volume)
    if not expected - cap_volume - slack <= sum(volumes) <= expected + slack:
        # The kernel's volumes are unreliable on wavy faces: measure again on meshes.
        volumes = [g.mesh_volume(v) for v in voids]
        expected = box_volume - sum(g.mesh_volume(s.wrapped) for s in part_solids)
    if not expected - cap_volume - slack <= sum(volumes) <= expected + slack:
        raise g.GeometryError(
            f"void volume {sum(volumes):.1f} is inconsistent with box - part {expected:.1f}"
        )
    outside = [i for i, v in enumerate(voids) if _contains(v, lo + 0.05)]
    if len(outside) != 1:
        raise g.GeometryError("could not identify the exterior void")
    exterior = outside[0]

    found = []
    for port, centre, out in ports:
        probe = centre - out
        where = [i for i, v in enumerate(voids) if _contains(v, probe)]
        if not where:
            return False, None, _fail(
                f"port '{port.name}' is blocked: material 1.0 mm inside the opening "
                f"(required open){_at(probe)}",
                "open", "solid", location=probe,
            )
        found.append(where[0])
    for (port, centre, out), index in zip(ports, found):
        if index == exterior:
            return False, None, _fail(
                f"leak: the passage from port '{port.name}' opens to the outside "
                f"(required sealed except at the ports){_at(centre - out)}",
                "sealed", "leak", location=centre - out,
            )
    for (port, centre, out), index in zip(ports, found):
        if index != found[0]:
            return False, None, _fail(
                f"port '{port.name}' is not connected to port '{ports[0][0].name}' "
                f"(required one shared passage){_at(centre - out)}",
                "connected", "separate", location=centre - out,
            )
    if c.forbid_trapped:
        trapped = [
            i for i in range(len(voids)) if i not in (exterior, found[0]) and volumes[i] > 0.01
        ]
        if trapped:
            worst = max(trapped, key=lambda i: volumes[i])
            where = g.centroid([voids[worst]])
            return False, None, _fail(
                f"{len(trapped)} sealed empty pocket(s), largest {volumes[worst]:.2f} mm^3 "
                f"(required none){_at(where)}",
                0.0, volumes[worst], volumes[worst], where,
            )

    mesh = g.to_mesh(Solid(voids[found[0]]), linear=0.02, angular=0.15)
    starts, ends, distance, area = g.wall_rays(mesh, 20000, with_area=True)

    def on_cap(points: np.ndarray) -> np.ndarray:
        mask = np.zeros(len(points), bool)
        for port, centre, out in ports:
            rel = points - centre
            along = rel @ out
            radial = np.linalg.norm(rel - along[:, None] * out, axis=1)
            mask |= (np.abs(along + 0.1) < 0.02) & (radial <= port.diameter / 2 + 2.02)
        return mask

    # The caps are not walls: drop rays that start or end on one.
    keep = ~(on_cap(starts) | on_cap(ends))
    starts, distance, area = starts[keep], distance[keep], area[keep]
    if not len(distance):
        raise g.GeometryError("no opposed walls found inside the passage, bore width unknown")
    i = int(np.argmin(distance))  # argmin returns the first NaN if any
    if not np.isnan(distance[i]):
        # As in min_wall: slivers where two bores graze each other are not a narrow bore.
        order = np.argsort(distance, kind="stable")
        enough = np.flatnonzero(np.cumsum(area[order]) >= c.min_area)
        if not len(enough):
            raise g.GeometryError("too little opposed wall inside the passage, bore width unknown")
        i = int(order[enough[0]])
    narrow = float(distance[i])
    if not narrow >= c.min_bore - 0.05:
        return False, narrow, _fail(
            f"passage narrows to {narrow:.2f} mm (required >= {c.min_bore:.2f} mm){_at(starts[i])}",
            c.min_bore, narrow, narrow - c.min_bore, starts[i],
        )
    if c.min_separation is not None:
        gap, point = _separation(c, ports, voids[found[0]], voids[exterior], float(np.linalg.norm(hi - lo)))
        if not gap >= c.min_separation - 1e-6:
            return False, gap, _fail(
                f"wall between the passage and the outside is only {gap:.2f} mm thick "
                f"(required >= {c.min_separation:.2f} mm in every direction){_at(point)}",
                c.min_separation, gap, gap - c.min_separation, point,
            )
    return True, narrow, None


def _separation(c, ports, passage, exterior, reach: float):
    """Exact distance from the passage void to the outside, and the nearest passage point.

    The two voids meet at every port, so the outside is first cut back by a disc of diameter
    `separation_cap` in front of each port, reaching past the padded bounding box. Starting from
    the true exterior void keeps bolt holes in it even if a cap cuts them off from the rest.
    """
    for port, _, _ in ports:
        # A narrower cap would make the rim of the opening itself count as a thin wall.
        if not (c.separation_cap - port.diameter) / 2 >= c.min_separation:
            raise ValueError(
                f"separation_cap {c.separation_cap:g} is too small for port '{port.name}' of "
                f"diameter {port.diameter:g} and min_separation {c.min_separation:g}"
            )
    pieces = [exterior]
    for _, centre, out in ports:
        cap = g.make_primitive(Cylinder(
            start=tuple(centre - 0.1 * out), end=tuple(centre + (reach + 1) * out),
            diameter=c.separation_cap,
        )).wrapped
        cut = []
        for piece in pieces:
            result = g.raw_solids(g.boolean(BRepAlgoAPI_Cut, piece, cap, "separation cap"))
            before = g.signed_volume(piece)
            after = sum(g.signed_volume(s) for s in result)
            slack = max(1.0, 1e-5 * before)
            if not before - g.signed_volume(cap) - slack <= after <= before + slack:
                before, after = g.mesh_volume(piece), sum(g.mesh_volume(s) for s in result)
            if not before - g.signed_volume(cap) - slack <= after <= before + slack:
                raise g.GeometryError("capped exterior void has an inconsistent volume")
            cut += result
        pieces = cut
    if not pieces:
        raise g.GeometryError("no exterior void left after capping the ports")
    return g.min_distance(Solid(passage), g.compound_of(pieces))


def _min_wall(c, bodies) -> Result:
    shape = _body(bodies, c.body)
    mesh = g.to_mesh(shape, linear=0.02, angular=0.15)
    thickness, where = g.thinnest_wall(mesh, c.samples, min_area=c.min_area)
    if not thickness >= c.thickness - c.tol:
        return False, thickness, _fail(
            f"min_wall is {thickness:.2f} mm (required >= {c.thickness:.2f} mm){_at(where)}",
            c.thickness, thickness, thickness - c.thickness, where,
        )
    reach, where = _thin_reach(c, mesh)
    if reach > c.max_reach * c.thickness:
        return False, thickness, _fail(
            f"thin material: a ball of {0.9 * c.thickness:.2f} mm does not fit inside '{c.body}' "
            f"within {reach:.1f} mm of this spot (required walls >= {c.thickness:.2f} mm; sharp "
            f"edges are allowed){_at(where)}",
            c.thickness, "thinner", location=where,
        )
    return True, thickness, None


def _thin_reach(c, mesh) -> tuple[float, tuple | None]:
    """How far thin material extends beyond where a ball of 0.9 * thickness fits inside the body.

    Edges and corners reach a little; a thin wall reaches as far as it is wide, whatever the
    angles of its faces. This is what catches ridged or tapered walls that have no parallel faces.
    """
    cell, radius = c.thickness * c.core_cell, 0.45 * c.thickness
    axes = _axes(*mesh.bounds, (0.0, 0.0, 0.0), cell)
    solid = g.voxelize(mesh, axes)
    core = ndimage.distance_transform_edt(solid, sampling=cell) >= radius
    if not core.any():
        return math.inf, tuple(mesh.bounds.mean(axis=0))
    beyond = ndimage.distance_transform_edt(~core, sampling=cell)
    beyond[~solid] = 0
    worst = np.unravel_index(int(beyond.argmax()), beyond.shape)
    return max(0.0, float(beyond[worst]) - radius), tuple(axes[k][worst[k]] for k in range(3))


def _seat(c, bodies) -> Result:
    shape = _body(bodies, c.body)
    start, end = np.array(c.start, float), np.array(c.end, float)
    length = float(np.linalg.norm(end - start))
    if not length > 0 or not 0 < c.inner_diameter < c.outer_diameter:
        raise ValueError("seat needs a positive length and inner < outer diameter")
    axis = (end - start) / length

    def filled(a: float, b: float) -> float:
        """Filled volume of the annulus between distances a and b from start."""
        tube = Tube(
            start=tuple(start + axis * a), end=tuple(start + axis * b),
            inner_diameter=c.inner_diameter, outer_diameter=c.outer_diameter,
        )
        return g.overlap(shape, g.make_primitive(tube))[0]

    area = math.pi / 4 * (c.outer_diameter**2 - c.inner_diameter**2)
    h = filled(0.0, length) / area
    seat = tuple(start + axis * h)
    if not h > SEAT_BAND:
        needed = max(c.min_height, SEAT_BAND)
        return False, h, _fail(
            f"no seat: only {h:.2f} mm of material under the bolt head along {length:.2f} mm "
            f"(required a flat face at height >= {needed:.2f} mm){_at(seat)}",
            needed, h, h - needed, seat,
        )
    rest = length - h
    if not rest > 0.02:
        return False, h, _fail(
            f"no seat: material fills the space up to {h:.2f} mm of {length:.2f} mm, so there is "
            f"no free face for the bolt head (required a face before the end){_at(seat)}",
            length - 0.02, h, h - (length - 0.02), seat,
        )
    gap = min(SEAT_BAND, rest / 2)  # the free length may be shorter than the band
    below = filled(0.0, h - SEAT_BAND) / (area * (h - SEAT_BAND))
    # All material above the face counts, but it is averaged over at most SEAT_REFERENCE mm:
    # otherwise a longer tube would dilute the same sliver until it passed.
    stray = filled(h + gap, length)
    above = stray / (area * min(rest - gap, SEAT_REFERENCE))
    if not (below >= c.min_below and above <= c.max_above):
        return False, h, _fail(
            f"seat is not one flat face at height {h:.2f} mm: {100 * below:.1f}% solid below it "
            f"(required >= {100 * c.min_below:g}%) and {100 * above:.2f}% solid above it (required <= "
            f"{100 * c.max_above:.2f}%, {stray:.2f} mm^3 of stray material); slope, "
            f"ledge, hole in the seat or floating material{_at(seat)}",
            "flat face", f"below {below:.3f}, above {above:.4f}", location=seat,
        )
    if not h >= c.min_height - 1e-6:
        return False, h, _fail(
            f"seat height is {h:.2f} mm (required >= {c.min_height:.2f} mm){_at(seat)}",
            c.min_height, h, h - c.min_height, seat,
        )
    if c.clear_diameter is not None and h + 0.05 < length:
        column = Cylinder(
            start=tuple(start + axis * (h + 0.05)), end=c.end, diameter=c.clear_diameter
        )
        blocked, centre = g.overlap(shape, g.make_primitive(column))
        if not blocked <= CLEAR_COLUMN_TOL:
            return False, h, _fail(
                f"space above the seat is obstructed: {blocked:.2f} mm^3 of material inside the "
                f"{c.clear_diameter:.2f} mm column for the bolt head and tool (required empty, "
                f"<= {CLEAR_COLUMN_TOL} mm^3){_at(centre)}",
                0.0, blocked, blocked, centre,
            )
    return True, h, None


def _axes(lo, hi, anchors, cell: float) -> list[np.ndarray]:
    """Voxel centres covering lo..hi with a spare cell each side; cell boundaries at anchors."""
    axes = []
    # The odd nudges keep the rays off mesh faces and edges that lie on round coordinates.
    for k, nudge in enumerate((0.00137, 0.00173, 0.00011)):
        first = math.floor((lo[k] - anchors[k]) / cell + 1e-6) - 1
        last = math.ceil((hi[k] - anchors[k]) / cell - 1e-6) + 1
        if last - first > 2000:
            raise ValueError("cell is too small for this body")
        axes.append(anchors[k] + (np.arange(first, last) + 0.5) * cell + nudge)
    return axes


def _inside(p, points: list[np.ndarray], tol: float = 0.0) -> np.ndarray:
    """Which grid points lie inside the primitive (analytic), grown by `tol`."""
    x, y, z = np.meshgrid(*points, indexing="ij", sparse=True)
    if p.kind == "box":
        return (
            (x >= p.min[0] - tol) & (x <= p.max[0] + tol)
            & (y >= p.min[1] - tol) & (y <= p.max[1] + tol)
            & (z >= p.min[2] - tol) & (z <= p.max[2] + tol)
        )
    start, end = np.array(p.start, float), np.array(p.end, float)
    length = float(np.linalg.norm(end - start))
    a = (end - start) / length
    rx, ry, rz = x - start[0], y - start[1], z - start[2]
    along = rx * a[0] + ry * a[1] + rz * a[2]
    radial2 = rx**2 + ry**2 + rz**2 - along**2
    mask = (along >= -tol) & (along <= length + tol)
    if p.kind == "cylinder":
        return mask & (radial2 <= (p.diameter / 2 + tol) ** 2)
    inner = max(0.0, p.inner_diameter / 2 - tol)
    return mask & (radial2 >= inner**2) & (radial2 <= (p.outer_diameter / 2 + tol) ** 2)


def _anchored(solid: np.ndarray, regions, axes: list[np.ndarray]) -> np.ndarray:
    """Voxels of the face-connected pieces of `solid` that touch any region."""
    labels, _ = ndimage.label(solid)
    touched = np.zeros(solid.shape, bool)
    for region in regions:
        touched |= _inside(region, axes)
    ids = np.unique(labels[touched & solid])
    return np.isin(labels, ids[ids > 0])


def _load_path(c, bodies) -> Result:
    shape = _body(bodies, c.body)
    if not c.cell > 0 or not c.hi > c.lo or not c.sources or not c.sinks:
        raise ValueError("load path needs cell > 0, hi > lo, sources and sinks")
    mesh = g.to_mesh(shape, linear=0.05, angular=0.2)
    # z is aligned so that lo is a cell boundary.
    axes = _axes(*mesh.bounds, (0.0, 0.0, c.lo), c.cell)
    solid = g.voxelize(mesh, axes, carve=True)
    z = axes[2]
    bottom, top = np.searchsorted(z, c.lo), np.searchsorted(z, c.hi)
    band = solid[:, :, bottom:top]
    above = _anchored(solid[:, :, top:], c.sources, [axes[0], axes[1], z[top:]])
    below = _anchored(solid[:, :, :bottom], c.sinks, [axes[0], axes[1], z[:bottom]])

    area, where = 0.0, None
    count = int(band.sum())
    if count and above.shape[2] and below.shape[2]:
        ids = np.full(band.shape, -1, np.int64)
        ids[band] = np.arange(count)
        source, sink = count, count + 1
        rows, cols = [], []
        for axis in range(3):
            a = np.moveaxis(ids, axis, 0)
            u, v = a[:-1].ravel(), a[1:].ravel()
            keep = (u >= 0) & (v >= 0)
            rows += [u[keep], v[keep]]
            cols += [v[keep], u[keep]]
        into = ids[:, :, -1][(ids[:, :, -1] >= 0) & above[:, :, 0]]
        out = ids[:, :, 0][(ids[:, :, 0] >= 0) & below[:, :, -1]]
        rows += [np.full(len(into), source), out]
        cols += [into, np.full(len(out), sink)]
        rows, cols = np.concatenate(rows), np.concatenate(cols)
        if len(into) and len(out):
            capacity = coo_matrix(
                (np.ones(len(rows), np.int32), (rows, cols)), shape=(count + 2, count + 2)
            ).tocsr()
            result = maximum_flow(capacity, source, sink)
            area = float(result.flow_value) * c.cell**2
            if not area >= c.min_area:
                # The cut: faces leaving the part of the graph still reachable from the source.
                residual = (capacity - result.flow).tocsr()
                residual.data = (residual.data > 0).astype(np.int8)
                residual.eliminate_zeros()
                seen = np.zeros(count + 2, bool)
                seen[breadth_first_order(residual, source, return_predecessors=False)] = True
                cut = seen[rows] & ~seen[cols]
                nodes = np.where(rows[cut] < count, rows[cut], cols[cut])
                nodes = nodes[nodes < count]
                if len(nodes):
                    cells = np.argwhere(band)[nodes]
                    where = (
                        axes[0][cells[:, 0]].mean(),
                        axes[1][cells[:, 1]].mean(),
                        z[bottom + cells[:, 2]].mean(),
                    )
    if area >= c.min_area:
        return True, area, None
    reason = ""
    if not above.any():
        reason = "; no material above the band is connected to the load points"
    elif not below.any():
        reason = "; no material below the band is connected to the supports"
    return False, area, _fail(
        f"load-carrying area between z = {c.lo:g} and z = {c.hi:g} is {area:.1f} mm^2 "
        f"(required >= {c.min_area:.1f} mm^2){reason}{_at(where)}",
        c.min_area, area, area - c.min_area, where,
    )


def _escape_point(free: np.ndarray, start: np.ndarray, region: np.ndarray, axes) -> tuple:
    """Where the shortest way from the outside to the voxel `start` enters the region."""
    ids = np.full(free.shape, -1, np.int64)
    count = int(free.sum())
    ids[free] = np.arange(count)
    rows, cols = [], []
    for axis in range(3):
        a = np.moveaxis(ids, axis, 0)
        u, v = a[:-1].ravel(), a[1:].ravel()
        keep = (u >= 0) & (v >= 0)
        rows += [u[keep], v[keep]]
        cols += [v[keep], u[keep]]
    border = np.ones(free.shape, bool)
    border[1:-1, 1:-1, 1:-1] = False
    edge = ids[border & free]
    rows.append(np.full(len(edge), count))
    cols.append(edge)
    rows, cols = np.concatenate(rows), np.concatenate(cols)
    graph = coo_matrix((np.ones(len(rows), np.int8), (rows, cols)), shape=(count + 1,) * 2).tocsr()
    _, before = breadth_first_order(graph, count, return_predecessors=True)
    inside = region[free]
    node = int(ids[tuple(start)])
    while before[node] != count and inside[before[node]]:
        node = int(before[node])
    cell = np.argwhere(free)[node]
    return tuple(float(axes[k][cell[k]]) for k in range(3))


def _contained(c, bodies) -> Result:
    meshes = [g.to_mesh(_body(bodies, n), linear=0.05, angular=0.2) for n in c.bodies]
    if not meshes or not c.cell > 0 or not c.ball > 0:
        raise ValueError("contained check needs bodies, cell > 0 and ball > 0")
    pad = c.ball + 1  # room for the ball outside the bodies
    lo = np.min([m.bounds[0] for m in meshes] + [c.region.min], axis=0) - pad
    hi = np.max([m.bounds[1] for m in meshes] + [c.region.max], axis=0) + pad
    axes = _axes(lo, hi, (0.0, 0.0, 0.0), c.cell)
    if math.prod(len(a) for a in axes) > 40_000_000:
        raise ValueError("cell is too small for these bodies")
    solid = np.zeros([len(a) for a in axes], bool)
    for mesh in meshes:
        solid |= g.voxelize(mesh, axes)
    if not solid.any():
        raise g.GeometryError("voxelisation found no material")
    region = _inside(c.region, axes)
    if not region.any():
        raise ValueError("region is smaller than a cell")

    def way_out(free: np.ndarray) -> np.ndarray:
        labels, _ = ndimage.label(free)
        faces = [labels.take(i, axis=k).ravel() for k in range(3) for i in (0, -1)]
        outside = np.unique(np.concatenate(faces))
        return region & np.isin(labels, outside[outside > 0])

    # The distance to the nearest solid voxel is never less than the distance to the surface, so
    # a ball held at this precision is held. Otherwise measure the doubtful positions properly.
    room = ndimage.distance_transform_edt(~solid, sampling=c.cell)
    free = room >= c.ball / 2
    escaping = way_out(free)
    if escaping.any():
        points = np.vstack([
            np.vstack([m.vertices, trimesh.sample.sample_surface(m, int(60 * m.area) + 1, seed=0)[0]])
            for m in meshes
        ])
        doubt = np.argwhere(free & (room < c.ball / 2 + 2 * c.cell))
        at = np.column_stack([axes[k][doubt[:, k]] for k in range(3)])
        near, _ = cKDTree(points).query(at, distance_upper_bound=c.ball / 2 + 3 * c.cell, workers=2)
        free[tuple(doubt[near < c.ball / 2].T)] = False
        escaping = way_out(free)
    volume = float(escaping.sum()) * c.cell**3
    if not escaping.any():
        return True, volume, None
    cells = np.argwhere(escaping)
    # The most central escaping position: walk from there back towards the outside.
    centre = np.array([(c.region.min[k] + c.region.max[k]) / 2 for k in range(3)])
    points = np.column_stack([axes[k][cells[:, k]] for k in range(3)])
    start = cells[int(np.argmin(np.linalg.norm(points - centre, axis=1)))]
    where = _escape_point(free, start, region, axes)
    return False, volume, _fail(
        f"a {c.ball:g} mm ball is not contained by {c.bodies}: it can get from the region "
        f"{_fmt(c.region.min)} to {_fmt(c.region.max)} to the outside (required no way out), "
        f"leaving the region{_at(where)}",
        "contained", "escapes", location=where,
    )


# Corners of the reference cube [-1, 1]^3; bit order x, y, z.
_CORNERS = np.array([(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)])


def _element_stiffness(size: float, young: float, poisson: float) -> np.ndarray:
    """24 x 24 stiffness of a cube: 8-node hexahedron with incompatible bending modes.

    The extra modes (condensed out) stop the shear locking that would otherwise make walls only
    one or two cells thick far too stiff.
    """
    if not young > 0 or not -1 < poisson < 0.5:
        raise ValueError("stiffness needs a positive modulus and -1 < Poisson's ratio < 0.5")
    lame = young * poisson / ((1 + poisson) * (1 - 2 * poisson))
    shear = young / (2 * (1 + poisson))
    law = np.zeros((6, 6))
    law[:3, :3] = lame
    law[:3, :3] += 2 * shear * np.eye(3)
    law[3:, 3:] = shear * np.eye(3)

    def strain(gradients: np.ndarray) -> np.ndarray:
        """Strain-displacement matrix from shape-function gradients (n x 3)."""
        B = np.zeros((6, 3 * len(gradients)))
        for n, (dx, dy, dz) in enumerate(gradients):
            B[:, 3 * n : 3 * n + 3] = [
                [dx, 0, 0], [0, dy, 0], [0, 0, dz], [dy, dx, 0], [0, dz, dy], [dz, 0, dx]
            ]
        return B

    signs = 2 * _CORNERS - 1
    full = np.zeros((33, 33))
    for point in (2 * _CORNERS - 1) / math.sqrt(3):
        terms = 1 + signs * point
        nodal = np.column_stack([
            signs[:, k] * terms[:, (k + 1) % 3] * terms[:, (k + 2) % 3] / 8 for k in range(3)
        ])
        B = np.hstack([strain(nodal * 2 / size), strain(np.diag(-2 * point) * 2 / size)])
        full += B.T @ law @ B * (size / 2) ** 3
    return full[:24, :24] - full[:24, 24:] @ np.linalg.solve(full[24:, 24:], full[24:, :24])


def _octant_labels() -> np.ndarray:
    """For each of the 256 ways to fill the eight cells around a node: which face-connected group
    each cell belongs to (row: pattern, column: cell, in _CORNERS order)."""
    table = np.zeros((256, 8), np.int64)
    for pattern in range(256):
        full = np.array([(pattern >> o) & 1 for o in range(8)], bool).reshape(2, 2, 2)
        table[pattern] = np.maximum(ndimage.label(full)[0].ravel() - 1, 0)
    return table


_OCTANT_LABELS = _octant_labels()


def _split_nodes(solid: np.ndarray, cells: np.ndarray, shape_n: tuple) -> np.ndarray:
    """Node ids (8 * grid node + group) per element corner. Elements that meet only along an edge
    or at a corner get separate copies of the node, so a slit running at an angle to the grid does
    not leave a row of hinges behind."""
    padded = np.pad(solid, 1)
    pattern = np.zeros(shape_n, np.int64)
    for o, (i, j, k) in enumerate(_CORNERS):
        pattern |= padded[i : i + shape_n[0], j : j + shape_n[1], k : k + shape_n[2]].astype(np.int64) << o
    ids = np.empty((len(cells), 8), np.int64)
    for a, corner in enumerate(_CORNERS):
        node = cells + corner
        flat = np.ravel_multi_index(tuple(node.T), shape_n)
        # Seen from its corner a, the element itself is the opposite cell around that node.
        ids[:, a] = 8 * flat + _OCTANT_LABELS[pattern.ravel()[flat], 7 - a]
    return ids


def _assemble_split(elements: np.ndarray, count: int, Ke: np.ndarray) -> bsr_matrix:
    """As _assemble, for nodes with several copies, where the 27-neighbour stencil is ambiguous."""
    a, b = (m.ravel() for m in np.meshgrid(np.arange(8), np.arange(8), indexing="ij"))
    pairs = elements[:, a] * count + elements[:, b]
    keys, where = np.unique(pairs, return_inverse=True)
    where = where.reshape(-1)
    values = np.empty((len(keys), 3, 3))
    for r in range(3):
        for s in range(3):
            weight = np.broadcast_to(Ke[3 * a + r, 3 * b + s], pairs.shape).ravel()
            values[:, r, s] = np.bincount(where, weight, len(keys))
    indptr = np.searchsorted(keys, np.arange(count + 1) * count)
    return bsr_matrix((values, keys % count, indptr), shape=(3 * count, 3 * count))


def _assemble(elements: np.ndarray, count: int, Ke: np.ndarray) -> bsr_matrix:
    """Global stiffness in 3 x 3 blocks. `elements` holds node ids in _CORNERS order."""
    # On a regular grid each node couples to at most 27 neighbours: fill that stencil directly.
    values = np.zeros((count, 27, 3, 3))
    column = np.full((count, 27), -1, np.int64)
    for a in range(8):
        for b in range(8):
            d = _CORNERS[b] - _CORNERS[a] + 1
            slot = 9 * d[0] + 3 * d[1] + d[2]
            rows = elements[:, a]  # unique: a node is corner `a` of at most one element
            values[rows, slot] += Ke[3 * a : 3 * a + 3, 3 * b : 3 * b + 3]
            column[rows, slot] = elements[:, b]
    used = column >= 0
    indptr = np.concatenate([[0], np.cumsum(used.sum(axis=1))])
    return bsr_matrix((values[used], column[used], indptr), shape=(3 * count, 3 * count))


class _NotHeld(Exception):
    def __init__(self, message: str, location=None):
        super().__init__(message)
        self.location = location


def _deflections(c, shape) -> tuple[np.ndarray, list]:
    """Mean deflection (loads x 3 directions) in mm, and the centre of each loaded node set."""
    if not c.cell > 0 or not c.clamps or not c.loads or not c.force > 0:
        raise ValueError("stiffness needs cell > 0, force > 0, clamps and loads")
    mesh = g.to_mesh(shape, linear=0.05, angular=0.2)
    lo, hi = mesh.bounds
    if math.prod((hi - lo) / c.cell + 2) > 20_000_000:
        raise ValueError("cell is too small for this body")
    axes = _axes(lo, hi, lo, c.cell)
    solid = g.voxelize(mesh, axes, carve=True)
    if solid.sum() > MAX_ELEMENTS:
        raise ValueError("cell is too small for this body")
    nodes = [
        lo[k] + (np.arange(len(a) + 1) + math.floor((a[0] - lo[k]) / c.cell)) * c.cell
        for k, a in enumerate(axes)
    ]
    shape_n = tuple(len(n) for n in nodes)

    def node_mask(region) -> np.ndarray:
        return _inside(region, nodes, 0.01).ravel()

    clamped = np.zeros(math.prod(shape_n), bool)
    for region in c.clamps:
        clamped |= node_mask(region)
    cells = np.argwhere(solid)
    split = _split_nodes(solid, cells, shape_n)
    corners = split // 8
    # Face-connected pieces: voxels sharing only an edge or a corner are not joined.
    labels = ndimage.label(solid)[0][solid]
    anchored = np.unique(labels[clamped[corners].any(axis=1)])
    if not len(anchored):
        raise _NotHeld(
            "no material is inside any clamp region (required material there)",
            tuple(g.make_primitive(c.clamps[0]).center()),
        )
    keep = np.isin(labels, anchored)
    copies, elements = np.unique(split[keep], return_inverse=True)
    elements = elements.reshape(-1, 8)
    used = copies // 8  # grid node behind each copy
    index = np.column_stack(np.unravel_index(used, shape_n))
    coords = np.column_stack([nodes[k][index[:, k]] for k in range(3)])
    fixed = clamped[used]

    loaded = []
    for i, region in enumerate(c.loads):
        mask = node_mask(region)
        ids = np.flatnonzero(mask[used])
        if not len(ids):
            where = tuple(g.make_primitive(region).center())
            reason = (
                "the material there is not connected to any clamp" if mask[corners].any()
                else "there is no material there"
            )
            raise _NotHeld(f"load {i} is not held: {reason} (required a path to a clamp)", where)
        loaded.append(ids)
    for piece in anchored:
        held = np.unique(elements[labels[keep] == piece])
        held = coords[held[fixed[held]]]
        if np.linalg.matrix_rank(held - held.mean(axis=0), tol=1e-6) < 2:
            raise _NotHeld(
                "a clamp holds a piece only at a point or along one line, so it can swing freely "
                "(required a clamped area)",
                tuple(held[0]),
            )

    free = np.flatnonzero(~fixed)
    centres = [tuple(coords[ids].mean(axis=0)) for ids in loaded]
    result = np.zeros((len(loaded), 3))
    if not len(free):
        return result, centres
    Ke = _element_stiffness(c.cell, c.youngs_modulus, c.poissons_ratio)
    dofs = (3 * free[:, None] + np.arange(3)).ravel()
    assemble = _assemble if len(np.unique(used)) == len(used) else _assemble_split
    A = assemble(elements, len(used), Ke).tocsr()[dofs][:, dofs].tobsr((3, 3))
    # Rigid body motions: the near-null space smoothed aggregation must reproduce.
    x, y, z = (coords[free] - coords[free].mean(axis=0)).T
    B = np.zeros((len(free), 3, 6))
    B[:, :, :3] = np.eye(3)
    B[:, 0, 4], B[:, 0, 5] = z, -y
    B[:, 1, 3], B[:, 1, 5] = -z, x
    B[:, 2, 3], B[:, 2, 4] = y, -x
    solver = pyamg.smoothed_aggregation_solver(
        A, B=B.reshape(-1, 6), smooth=("energy", {"krylov": "cg", "maxiter": 2}), max_coarse=300
    )
    preconditioner = solver.aspreconditioner(cycle="V")
    for i, ids in enumerate(loaded):
        for axis in range(3):
            force = np.zeros(3 * len(used))
            force[3 * ids + axis] = c.force / len(ids)
            rhs = force[dofs]
            if not rhs.any():
                continue
            u, info = cg(A, rhs, rtol=CG_TOL, maxiter=500, M=preconditioner)
            if info != 0 or not np.linalg.norm(A @ u - rhs) <= 1e-5 * np.linalg.norm(rhs):
                raise _NotHeld(
                    f"the deflection solve for load {i} along {'xyz'[axis]} did not converge "
                    "(required a solvable, firmly held structure)",
                    centres[i],
                )
            # Mean displacement along the load = work done / total force.
            result[i, axis] = float(rhs @ u) / c.force
    return result, centres


def _stiffness(c, bodies) -> Result:
    shape = _body(bodies, c.body)
    try:
        deflection, centres = _deflections(c, shape)
    except _NotHeld as exc:
        return False, math.inf, _fail(
            f"{exc}{_at(exc.location)}", c.max_deflection, "not held", location=exc.location
        )
    i, axis = np.unravel_index(int(np.argmax(deflection)), deflection.shape)
    worst = float(deflection[i, axis])
    if worst <= c.max_deflection:
        return True, worst, None
    return False, worst, _fail(
        f"deflection is {worst:.3f} mm under {c.force:g} N along {'xyz'[axis]} on load {i} "
        f"(required <= {c.max_deflection:.3f} mm){_at(centres[i])}",
        c.max_deflection, worst, worst - c.max_deflection, centres[i],
    )


def _min_gap(c, bodies) -> Result:
    mesh = g.to_mesh(_body(bodies, c.body), linear=0.02, angular=0.15)
    area, gap, where = g.narrow_gaps(mesh, c.gap, c.samples, c.run)
    if area <= c.max_area:
        return True, area, None
    return False, area, _fail(
        f"slit in '{c.body}': facing surfaces only {gap:.3f} mm apart across empty space, over "
        f"{area:.1f} mm^2 of surface (required >= {c.gap:.2f} mm){_at(where)}",
        c.gap, gap, gap - c.gap, where,
    )


def _slide_clear(c, bodies) -> Result:
    mover = g.to_mesh(_body(bodies, c.mover), linear=0.02, angular=0.15)
    if not c.spacing > 0 or not (c.obstacles or c.obstacle_regions):
        raise ValueError("slide_clear needs spacing > 0 and an obstacle")
    things = [(f"'{n}'", g.to_mesh(_body(bodies, n), linear=0.02, angular=0.15)) for n in c.obstacles]
    things += [(_describe(r), g.to_mesh(g.make_primitive(r))) for r in c.obstacle_regions]
    # The odd nudges keep the lines off mesh edges that lie on round coordinates.
    ys, zs = (
        np.arange(mover.bounds[0][k] + nudge * c.spacing, mover.bounds[1][k], c.spacing)
        for k, nudge in ((1, 0.4137), (2, 0.3719))
    )

    def ends(mesh, combine, start):
        i, j, x = g.line_hits(mesh.vertices[:, [1, 2, 0]], mesh.faces, ys, zs)
        out = np.full((len(ys), len(zs)), start)
        combine.at(out, (i, j), x)
        return out

    back = ends(mover, np.minimum, np.inf)  # rearmost point of the mover on each line
    if not np.isfinite(back).any():
        raise g.GeometryError("no line crosses the mover")
    worst, where, struck = -math.inf, None, ""
    for label, mesh in things:
        reach = ends(mesh, np.maximum, -np.inf) - back
        i, j = np.unravel_index(int(np.argmax(reach)), reach.shape)
        if reach[i, j] > worst:
            worst, struck = float(reach[i, j]), label
            where = (float(back[i, j] + reach[i, j]), float(ys[i]), float(zs[j]))
    if worst <= 1e-6:
        return True, max(worst, -1e6), None
    return False, worst, _fail(
        f"sliding '{c.mover}' along +x runs into {struck}: its material lies ahead of "
        f"'{c.mover}' on the same line (required none){_at(where)}",
        0.0, worst, worst, where,
    )


def _ball_path(c, bodies) -> Result:
    part = _body(bodies, c.body)
    if len(c.ports) < 2 or not c.ball > 0 or not c.cell > 0:
        raise ValueError("ball path needs two ports, ball > 0 and cell > 0")
    mesh = g.to_mesh(part, linear=0.02, angular=0.15)
    axes = _axes(*mesh.bounds, (0.0, 0.0, 0.0), c.cell)
    if math.prod(len(a) for a in axes) > 60_000_000:
        raise ValueError("cell is too small for this body")
    solid = g.voxelize(mesh, axes)
    seeds = []
    for port in c.ports:
        centre, out = np.array(port.center, float), np.array(port.outward, float)
        # Stop the ball leaving: everything beyond the opening's plane is a wall for this test.
        k = int(np.argmax(np.abs(out)))
        beyond = (axes[k] - centre[k]) * np.sign(out[k]) > 0
        solid[tuple(beyond if a == k else slice(None) for a in range(3))] = True
        probe = centre - out * (c.ball / 2 + 2 * c.cell)
        seeds.append(tuple(int(np.argmin(np.abs(axes[a] - probe[a]))) for a in range(3)))
    room = ndimage.distance_transform_edt(~solid, sampling=c.cell)
    free, _ = ndimage.label(room >= c.ball / 2)
    found = []
    for port, seed in zip(c.ports, seeds):
        # The best position within a cell or two of the port axis.
        near = tuple(slice(max(0, s - 2), s + 3) for s in seed)
        ids = np.unique(free[near])
        found.append({int(i) for i in ids if i > 0})
        if not found[-1]:
            return False, None, _fail(
                f"a {c.ball:g} mm ball does not fit into port '{port.name}'"
                f"{_at([axes[a][seed[a]] for a in range(3)])}",
                c.ball, 2 * float(room[near].max()), location=[axes[a][seed[a]] for a in range(3)],
            )
    shared = set.intersection(*found)
    if shared:
        return True, c.ball, None
    other = next((i for i in range(1, len(found)) if not found[0] & found[i]), 1)
    return False, None, _fail(
        f"a {c.ball:g} mm ball cannot roll from port '{c.ports[0].name}' to port "
        f"'{c.ports[other].name}' (required a path at least that wide)",
        "connected", "blocked", location=c.ports[other].center,
    )


CHECKS = {
    "min_gap": _min_gap,
    "slide_clear": _slide_clear,
    "ball_path": _ball_path,
    "solid": _solid,
    "envelope": _envelope,
    "region_empty": _region_empty,
    "region_solid": _region_solid,
    "hole": _hole,
    "connected": _connected,
    "section_area": _section_area,
    "insertion": _insertion,
    "blocked": _blocked,
    "clearance": _clearance,
    "enclosed": _enclosed,
    "passage": _passage,
    "min_wall": _min_wall,
    "seat": _seat,
    "load_path": _load_path,
    "contained": _contained,
    "stiffness": _stiffness,
}


def _run(check, bodies) -> Result:
    try:
        passed, metric, info = CHECKS[check.type](check, bodies)
        if metric is not None and math.isnan(metric):
            raise g.GeometryError("measurement is NaN")
        return passed, metric, info
    except _Missing as exc:
        return False, None, _fail(f"body '{exc.args[0]}' is missing from the submission")
    except Exception as exc:
        info = _fail(f"check could not be evaluated: {type(exc).__name__}: {exc}")
        return False, None, info | {"internal_error": True}


def evaluate(contract: HardenedContract, bodies: dict[str, Shape]) -> Report:
    names = [c.name for c in contract.checks]
    if not names or len(set(names)) != len(names):
        raise ValueError("contract needs at least one check and unique check names")
    checks = {name: False for name in names}
    diagnostics: list[Diagnostic] = []
    metrics: dict[str, float] = {}

    def run(check) -> None:
        passed, metric, info = _run(check, bodies)
        checks[check.name] = bool(passed)
        if metric is not None and math.isfinite(metric):
            metrics[check.name] = float(metric)
        if not passed:
            diagnostics.append(Diagnostic(rule=check.name, **info))

    for check in contract.checks:
        if check.type == "solid":
            run(check)
    gate_failed = bool(diagnostics)
    if not gate_failed:
        for check in contract.checks:
            if check.type != "solid":
                run(check)
    reward = 0.0 if gate_failed else sum(checks.values()) / len(checks)
    return Report(
        contract="hardened",
        passed=all(checks.values()),
        reward=reward,
        checks=checks,
        diagnostics=diagnostics,
        metrics=metrics,
    )
