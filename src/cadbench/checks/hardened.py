"""Hardened contract: one function per check type, exact B-rep tests where possible.

Each check returns (passed, metric or None, diagnostic fields or None).
"""

from __future__ import annotations

import math

import numpy as np
from build123d import Shape, Solid
from nanocct.BRepAlgoAPI import BRepAlgoAPI_Cut
from nanocct.BRepClass3d import BRepClass3d_SolidClassifier
from nanocct.gp import gp_Pnt
from nanocct.TopAbs import TopAbs_IN
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import breadth_first_order, maximum_flow

from .. import geometry as g
from ..schemas import Box, Cylinder, Diagnostic, HardenedContract, Report, Tube

Result = tuple[bool, float | None, dict | None]

EMPTY_BORE_TOL = 0.01  # mm^3 of material tolerated inside a bore that must be empty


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
        f"keep-out region holds {total:.2f} mm^3 of material from {c.bodies} "
        f"(required <= {c.max_volume:.2f} mm^3){_at(where)}",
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
        f"required solid region is {100 * fraction:.1f}% filled by '{c.body}' "
        f"(required >= {100 * c.min_fraction:.1f}%){_at(where)}",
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
    eps = 1e-3
    worst, at = math.inf, c.lo
    for value in _steps(c.lo, c.hi, c.step):
        # Look just to each side so a cut lying on a step face cannot borrow that face's area.
        sides = [v for v in (value - eps, value + eps) if c.lo <= v <= c.hi] or [value]
        for v in sides:
            area = g.section_area(shape, c.axis, v)
            if not area >= worst:
                worst, at = area, value
    if worst >= c.min_area:
        return True, worst, None
    where = np.array(tuple(shape.bounding_box().center()))
    where["xyz".index(c.axis)] = at
    return False, worst, _fail(
        f"section area normal to {c.axis} is {worst:.1f} mm^2 at {c.axis} = {at:.2f} "
        f"(required >= {c.min_area:.1f} mm^2 from {c.lo:g} to {c.hi:g}){_at(where)}",
        c.min_area, worst, worst - c.min_area, where,
    )


def _insertion(c, bodies) -> Result:
    if isinstance(c.mover, str):
        mover = _body(bodies, c.mover)
    else:
        mover = g.make_primitive(c.mover)
    obstacles = [_body(bodies, n) for n in c.obstacles]
    direction = np.array(c.direction, float)
    norm = float(np.linalg.norm(direction))
    if not norm > 0 or not obstacles:
        raise ValueError("insertion needs a non-zero direction and an obstacle")
    direction /= norm
    worst, at, where = 0.0, 0.0, None
    for t in _steps(0.0, c.travel, c.step):
        moved = g.translated(mover, tuple(direction * t))
        total, centre = 0.0, None
        for obstacle in obstacles:
            volume, point = g.overlap(moved, obstacle)
            total += volume
            centre = centre or point
        if total > worst:
            worst, at, where = total, t, centre
    if worst <= c.max_overlap:
        return True, worst, None
    label = c.mover if isinstance(c.mover, str) else c.mover.kind
    return False, worst, _fail(
        f"moving '{label}' collides with {c.obstacles}: overlap {worst:.2f} mm^3 at {at:.1f} mm "
        f"of {c.travel:g} mm travel (required <= {c.max_overlap:.2f} mm^3){_at(where)}",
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


def _face_grid(region: Box, spacing: float) -> tuple[np.ndarray, np.ndarray]:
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
            points = np.empty((gu.size, 3))
            points[:, axis], points[:, u], points[:, v] = plane, gu.ravel(), gv.ravel()
            direction = np.zeros(3)
            direction[axis] = sign
            origins.append(points)
            directions.append(np.tile(direction, (gu.size, 1)))
    return np.vstack(origins), np.vstack(directions)


def _enclosed(c, bodies) -> Result:
    meshes = [g.to_mesh(_body(bodies, n)) for n in c.bodies]
    origins, directions = _face_grid(c.region, c.spacing)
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
    starts, ends, distance = g.wall_rays(mesh, 20000)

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
    starts, distance = starts[keep], distance[keep]
    if not len(distance):
        raise g.GeometryError("no opposed walls found inside the passage, bore width unknown")
    i = int(np.argmin(distance))
    narrow = float(distance[i])
    if narrow >= c.min_bore - 0.05:
        return True, narrow, None
    return False, narrow, _fail(
        f"passage narrows to {narrow:.2f} mm (required >= {c.min_bore:.2f} mm){_at(starts[i])}",
        c.min_bore, narrow, narrow - c.min_bore, starts[i],
    )


def _min_wall(c, bodies) -> Result:
    mesh = g.to_mesh(_body(bodies, c.body), linear=0.02, angular=0.15)
    thickness, where = g.thinnest_wall(mesh, c.samples)
    if thickness >= c.thickness - c.tol:
        return True, thickness, None
    return False, thickness, _fail(
        f"min_wall is {thickness:.2f} mm (required >= {c.thickness:.2f} mm){_at(where)}",
        c.thickness, thickness, thickness - c.thickness, where,
    )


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
    band = 0.15
    if not h > band:
        return False, h, _fail(
            f"no seat: only {h:.2f} mm of material under the bolt head along {length:.2f} mm "
            f"(required a flat face at height >= {max(c.min_height, band):.2f} mm){_at(seat)}",
            max(c.min_height, band), h, h - max(c.min_height, band), seat,
        )
    if not h < length - band:
        return False, h, _fail(
            f"no seat: material fills the space up to {h:.2f} mm of {length:.2f} mm, so there is "
            f"no free face for the bolt head (required a face before the end){_at(seat)}",
            length - band, h, h - (length - band), seat,
        )
    below = filled(0.0, h - band) / (area * (h - band))
    above = filled(h + band, length) / (area * (length - h - band))
    if not (below >= 0.98 and above <= 0.02):
        return False, h, _fail(
            f"seat is not one flat face at height {h:.2f} mm: {100 * below:.1f}% solid below it "
            f"(required >= 98%) and {100 * above:.1f}% solid above it (required <= 2%); slope, "
            f"ledge, hole in the seat or floating material{_at(seat)}",
            "flat face", f"below {below:.3f}, above {above:.3f}", location=seat,
        )
    if not h >= c.min_height - 1e-6:
        return False, h, _fail(
            f"seat height is {h:.2f} mm (required >= {c.min_height:.2f} mm){_at(seat)}",
            c.min_height, h, h - c.min_height, seat,
        )
    return True, h, None


def _inside(p, points: list[np.ndarray]) -> np.ndarray:
    """Which grid points lie inside the primitive (analytic)."""
    x, y, z = np.meshgrid(*points, indexing="ij", sparse=True)
    if p.kind == "box":
        return (
            (x >= p.min[0]) & (x <= p.max[0]) & (y >= p.min[1]) & (y <= p.max[1])
            & (z >= p.min[2]) & (z <= p.max[2])
        )
    start, end = np.array(p.start, float), np.array(p.end, float)
    length = float(np.linalg.norm(end - start))
    a = (end - start) / length
    rx, ry, rz = x - start[0], y - start[1], z - start[2]
    along = rx * a[0] + ry * a[1] + rz * a[2]
    radial2 = rx**2 + ry**2 + rz**2 - along**2
    mask = (along >= 0) & (along <= length)
    if p.kind == "cylinder":
        return mask & (radial2 <= (p.diameter / 2) ** 2)
    return mask & (radial2 >= (p.inner_diameter / 2) ** 2) & (radial2 <= (p.outer_diameter / 2) ** 2)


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
    lo, hi = mesh.bounds
    axes = []
    # x and y are nudged off round coordinates; z is aligned so that lo is a cell boundary.
    for k, (anchor, nudge) in enumerate(((0.0, 0.00137), (0.0, 0.00173), (c.lo, 0.00011))):
        first = math.floor((lo[k] - anchor) / c.cell) - 1
        last = math.ceil((hi[k] - anchor) / c.cell) + 1
        if last - first > 2000:
            raise ValueError("cell is too small for this body")
        axes.append(anchor + (np.arange(first, last) + 0.5) * c.cell + nudge)
    solid = g.voxelize(mesh, axes)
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


CHECKS = {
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
