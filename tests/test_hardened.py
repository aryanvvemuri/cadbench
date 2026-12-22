import math

import pytest
from build123d import Box, Compound, Cone, Cylinder, Plane, Pos, Rot, Solid

from cadbench import geometry as g
from cadbench.checks import hardened
from cadbench.schemas import HardenedContract


def box(x0, y0, z0, x1, y1, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def cyl(x, y, z0, z1, d):
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(d / 2, z1 - z0)


def P(x0, y0, z0, x1, y1, z1):
    return {"kind": "box", "min": (x0, y0, z0), "max": (x1, y1, z1)}


def run(check, **bodies):
    check = {"name": "c", **check}
    report = hardened.evaluate(HardenedContract(task="t", checks=[check]), bodies)
    assert not any(d.internal_error for d in report.diagnostics), report.diagnostics
    return report


def ok(check, **bodies):
    report = run(check, **bodies)
    assert report.passed and report.reward == 1.0, report.diagnostics
    return report


def bad(check, **bodies):
    report = run(check, **bodies)
    assert not report.passed and report.diagnostics
    return report


# ---------------------------------------------------------------- report logic
def test_solid_and_gate():
    ok({"type": "solid", "min_volume": 100}, part=Box(10, 10, 10))
    two = Compound([Box(5, 5, 5), Pos(20, 0, 0) * Box(5, 5, 5)])
    bad({"type": "solid"}, part=two)
    ok({"type": "solid", "count": 2}, part=two)
    bad({"type": "solid", "min_volume": 2000}, part=Box(10, 10, 10))
    bad({"type": "solid", "max_volume": 500}, part=Box(10, 10, 10))
    contract = HardenedContract(task="t", checks=[
        {"type": "envelope", "name": "env", "min": (-9, -9, -9), "max": (30, 9, 9)},
        {"type": "solid", "name": "solid"},
    ])
    report = hardened.evaluate(contract, {"part": two})
    assert report.reward == 0 and not report.passed
    assert report.checks == {"env": False, "solid": False}
    assert [d.rule for d in report.diagnostics] == ["solid"]


def test_reward_is_fraction_and_metrics_finite():
    contract = HardenedContract(task="t", checks=[
        {"type": "solid", "name": "solid"},
        {"type": "envelope", "name": "in", "min": (-9, -9, -9), "max": (9, 9, 9)},
        {"type": "envelope", "name": "out", "min": (-1, -9, -9), "max": (9, 9, 9)},
    ])
    report = hardened.evaluate(contract, {"part": Box(10, 10, 10)})
    assert report.reward == pytest.approx(2 / 3) and not report.passed
    assert all(math.isfinite(v) for v in report.metrics.values())


def test_missing_body():
    report = bad({"type": "clearance", "a": "box", "b": "lid", "min_gap": 0.1}, box=Box(1, 1, 1))
    assert "'lid' is missing" in report.diagnostics[0].message
    assert bad({"type": "solid"}).reward == 0


@pytest.mark.parametrize("error", [g.GeometryError("kernel said no"), ValueError("boom")])
def test_exception_never_passes(monkeypatch, error):
    def explode(*a, **k):
        raise error

    monkeypatch.setattr(g, "overlap", explode)
    contract = HardenedContract(task="t", checks=[
        {"type": "region_empty", "name": "c", "region": P(50, 50, 50, 60, 60, 60)}
    ])
    report = hardened.evaluate(contract, {"part": Box(1, 1, 1)})
    assert not report.passed and report.reward == 0
    assert report.diagnostics[0].internal_error and str(error) in report.diagnostics[0].message


def test_nan_fails(monkeypatch):
    monkeypatch.setattr(g, "thinnest_wall", lambda *a, **k: (float("nan"), None))
    contract = HardenedContract(task="t", checks=[{"type": "min_wall", "name": "c", "thickness": 1}])
    report = hardened.evaluate(contract, {"part": Box(5, 5, 5)})
    assert not report.passed and report.diagnostics[0].internal_error


# ---------------------------------------------------------------- simple geometry checks
def test_envelope():
    check = {"type": "envelope", "min": (-5, -5, -5), "max": (5, 5, 5)}
    ok(check, part=Box(10, 10, 10))
    d = bad(check, part=Pos(1, 0, 0) * Box(10, 10, 10)).diagnostics[0]
    assert d.delta == pytest.approx(1) and d.actual == pytest.approx(6)


def test_region_empty():
    check = {"type": "region_empty", "region": P(-2, -2, -2, 2, 2, 2)}
    ok(check, part=Box(10, 10, 10) - Box(4, 4, 20))
    bad(check, part=Box(10, 10, 10))


def test_region_solid():
    check = {"type": "region_solid", "region": P(-2, -2, -2, 2, 2, 2)}
    ok(check, part=Box(10, 10, 10))
    bad(check, part=Box(10, 10, 10) - cyl(0, 0, -5, 5, 2))


HOLE = {"type": "hole", "start": (0, 0, 0), "end": (0, 0, 6), "diameter": 5.5}
PLATE = box(-10, -10, 0, 10, 10, 6)


def test_hole_good():
    ok(HOLE, part=PLATE - cyl(0, 0, 0, 6, 5.5))


@pytest.mark.parametrize(
    "part",
    [
        PLATE + cyl(0, 0, 6, 16, 5.5),  # a peg standing where the hole should be
        box(-10, -10, -2, 10, 10, 0) + cyl(0, 0, 0, 6, 5.5),  # a bare peg
        PLATE - cyl(0, 0, 1, 6, 5.5),  # blind
        PLATE - cyl(0, 0, 0, 6, 7),  # oversize
        PLATE - cyl(0, 0, 0, 6, 4.5),  # undersize
        PLATE - cyl(1, 0, 0, 6, 5.5),  # off position
        PLATE - cyl(0, 0, 0, 6, 5.5) - box(3, -10, 0, 10, 10, 6),  # no wall on one side
    ],
    ids=["peg", "bare-peg", "blind", "oversize", "undersize", "offset", "thin-wall"],
)
def test_hole_bad(part):
    bad(HOLE, part=part)


def test_hole_solid_depth():
    part = PLATE - cyl(0, 0, 0, 6, 5.5) - (cyl(0, 0, 4, 6, 14) - cyl(0, 0, 4, 6, 5.5))
    bad(HOLE, part=part)
    ok({**HOLE, "solid_depth": 4}, part=part)


def test_connected():
    check = {"type": "connected", "regions": [P(0, 0, 0, 2, 2, 2), P(8, 8, 0, 10, 10, 2)]}
    ok(check, part=box(0, 0, 0, 10, 2, 2) + box(8, 0, 0, 10, 10, 2))
    edge = Compound([box(0, 0, 0, 5, 5, 2), box(5, 5, 0, 10, 10, 2)])
    bad(check, part=edge)


def test_section_area():
    check = {"type": "section_area", "axis": "z", "lo": 0, "hi": 10, "min_area": 90}
    ok(check, part=box(0, 0, 0, 10, 10, 10))
    notched = box(0, 0, 0, 10, 10, 10) - box(0, 2, 4.5, 10, 10, 5.5)
    d = bad(check, part=notched).diagnostics[0]
    assert d.actual == pytest.approx(20) and d.location[2] == pytest.approx(5)
    bad({**check, "hi": 12}, part=box(0, 0, 0, 10, 10, 10))


def test_insertion():
    check = {
        "type": "insertion", "mover": P(-1, -1, 0, 1, 1, 2), "direction": (0, 0, 2),
        "travel": 9, "step": 2,
    }
    ok(check, part=box(-5, -5, -2, 5, 5, 0))
    # Only the last position, at exactly `travel`, reaches this ledge.
    ledge = box(-5, -5, 10.5, 5, 5, 12)
    bad(check, part=ledge)
    ok({**check, "mover": "pin", "travel": 8}, part=ledge, pin=box(-1, -1, 0, 1, 1, 2))


RAIL = box(0, 0, 0, 20, 14, 2) + box(0, 0, 2, 20, 2, 10) + box(0, 12, 2, 20, 14, 10)
LIPS = box(0, 2, 8, 20, 4, 10) + box(0, 10, 8, 20, 12, 10)
LID = box(0, 2.2, 6, 20, 11.8, 7.8)
HELD = {
    "type": "blocked", "mover": "lid", "obstacle": "box", "offset": (0, 0, 1),
    "regions": [P(0, 0, 0, 20, 7, 20), P(0, 7, 0, 20, 14, 20)],
}


def test_blocked():
    ok(HELD, box=RAIL + LIPS, lid=LID)
    one_sided = RAIL + box(0, 2, 8, 20, 4, 10)
    ok({**HELD, "regions": []}, box=one_sided, lid=LID)
    d = bad(HELD, box=one_sided, lid=LID).diagnostics[0]
    assert "1 of 2 regions" in d.message and d.location[1] > 7
    bad({**HELD, "regions": []}, box=RAIL, lid=LID)
    bad(HELD, box=RAIL, lid=LID)


def test_clearance():
    check = {"type": "clearance", "a": "a", "b": "b", "min_gap": 0.1}
    ok(check, a=box(0, 0, 0, 5, 5, 5), b=box(5.1, 0, 0, 9, 5, 5))
    bad(check, a=box(0, 0, 0, 5, 5, 5), b=box(5.05, 0, 0, 9, 5, 5))
    bad(check, a=box(0, 0, 0, 5, 5, 5), b=box(1, 1, 1, 2, 2, 2))


def test_enclosed():
    shell = box(-6, -6, -6, 6, 6, 6) - box(-5, -5, -5, 5, 5, 5)
    check = {"type": "enclosed", "region": P(-5, -5, -5, 5, 5, 5), "bodies": ["box"]}
    ok(check, box=shell)
    d = bad(check, box=shell - box(-2, -2, 4, 2, 2, 7)).diagnostics[0]
    assert "+z" in d.message
    ok({**check, "bodies": ["box", "lid"]}, box=shell - box(-6, -6, 5, 6, 6, 6),
       lid=box(-6, -6, 5.1, 6, 6, 6))


# ---------------------------------------------------------------- passages
BLOCK = box(-15, -10, 0, 15, 10, 20)
RUN = Pos(0, 0, 8) * Rot(0, 90, 0) * Cylinder(4, 30)  # A to B along x
UP = cyl(0, 0, 8, 20, 8)  # C from the top
TEE = BLOCK - RUN - UP
PASSAGE = {
    "type": "passage", "min_bore": 6,
    "ports": [
        {"name": "A", "center": (-15, 0, 8), "outward": (-1, 0, 0), "diameter": 8},
        {"name": "B", "center": (15, 0, 8), "outward": (1, 0, 0), "diameter": 8},
        {"name": "C", "center": (0, 0, 20), "outward": (0, 0, 1), "diameter": 8},
    ],
}


def test_passage_good_tee():
    report = ok(PASSAGE, part=TEE)
    assert report.metrics["c"] >= 5.95


def test_passage_countersunk_mouth_is_not_thin():
    mouth = Pos(0, 0, 19.5) * Cone(4, 5, 1)
    ok(PASSAGE, part=TEE - mouth)


@pytest.mark.parametrize(
    "part, word",
    [
        (TEE - cyl(8, 0, 8, 20, 3), "leak"),
        (BLOCK - RUN - cyl(0, 0, 14, 20, 8), "not connected"),
        (TEE - box(8, 4, 12, 12, 8, 16), "sealed empty pocket"),
        (BLOCK - RUN, "blocked"),
        (TEE + (cyl(0, 0, 13, 15, 8) - cyl(0, 0, 13, 15, 4)), "narrows"),
    ],
    ids=["leak", "dead-end", "trapped", "no-port", "narrow"],
)
def test_passage_bad(part, word):
    d = bad(PASSAGE, part=part).diagnostics[0]
    assert word in d.message, d.message


def test_passage_trapped_pocket_allowed_when_not_forbidden():
    ok({**PASSAGE, "forbid_trapped": False}, part=TEE - box(8, 4, 12, 12, 8, 16))


def test_min_wall():
    check = {"type": "min_wall", "thickness": 2.5, "samples": 500}
    ok(check, part=box(-10, -10, 0, 10, 10, 10) - cyl(0, 0, 0, 10, 15))  # wall exactly 2.5
    d = bad(check, part=box(-10, -10, 0, 10, 10, 10) - cyl(0, 0, 0, 10, 17)).diagnostics[0]
    assert d.actual == pytest.approx(1.5, abs=0.05) and d.location is not None


# ---------------------------------------------------------------- seat
# Wall from z=0 to z=5 with a 4.5 mm hole; the wall thickness is "unknown" to the check.
SEAT = {
    "type": "seat", "start": (0, 0, 1), "end": (0, 0, 12),
    "inner_diameter": 4.8, "outer_diameter": 7, "min_height": 3,
}
WALL = box(-8, -8, 0, 8, 8, 5) - cyl(0, 0, 0, 5, 4.5)


def test_seat_good():
    assert ok(SEAT, part=WALL).metrics["c"] == pytest.approx(4)
    ok(SEAT, part=box(-8, -8, 0, 8, 8, 8) - cyl(0, 0, 0, 8, 4.5))


@pytest.mark.parametrize(
    "part, word",
    [
        (WALL - Pos(0, 0, 5) * Rot(0, 8, 0) * Box(30, 30, 2), "not one flat face"),
        (box(-8, -8, 0, 8, 8, 3) - cyl(0, 0, 0, 3, 4.5), "seat height"),
        (WALL + (cyl(0, 0, 8, 9, 7) - cyl(0, 0, 8, 9, 4.8)), "not one flat face"),
        (WALL - box(0, 0, 3, 8, 8, 5), "not one flat face"),
        (box(20, 20, 0, 30, 30, 5), "no seat"),
        (box(-8, -8, 0, 8, 8, 20) - cyl(0, 0, 0, 20, 4.5), "no seat"),
    ],
    ids=["slope", "too-low", "floating-washer", "ledge", "no-material", "no-free-face"],
)
def test_seat_bad(part, word):
    d = bad(SEAT, part=part).diagnostics[0]
    assert word in d.message, d.message


# ---------------------------------------------------------------- load path
def load(sources, sinks, **kw):
    return {
        "type": "load_path", "sources": sources, "sinks": sinks, "lo": 5, "hi": 25,
        "cell": 0.5, "min_area": 150, **kw,
    }


TOP = P(-50, -50, 30, 50, 50, 40)
BOTTOM = P(-50, -50, -10, 50, 50, 1)


def test_load_path_straight_column():
    report = ok(load([TOP], [BOTTOM]), part=box(0, 0, 0, 10, 20, 35))
    assert report.metrics["c"] == pytest.approx(200, rel=0.05)


def test_load_path_dangling_block_does_not_help():
    base = box(0, 0, 0, 30, 20, 5)
    neck = box(0, 0, 5, 3, 3, 25)
    head = box(0, 0, 25, 30, 20, 35)
    hanging = box(8, 0, 7, 28, 20, 25)  # hangs from the head, stops short of the base
    d = bad(load([TOP], [BOTTOM]), part=base + neck + head + hanging).diagnostics[0]
    assert d.actual <= 9.5 and d.location is not None


def test_load_path_parallel_columns_add_up():
    part = (
        box(0, 0, 0, 30, 10, 5) + box(0, 0, 5, 5, 10, 25) + box(20, 0, 5, 30, 10, 25)
        + box(0, 0, 25, 30, 10, 35)
    )
    report = ok(load([TOP], [BOTTOM]), part=part)
    assert report.metrics["c"] == pytest.approx(150, rel=0.05)


def test_load_path_no_connection_and_bypass():
    gap = Compound([box(0, 0, 0, 10, 10, 10), box(0, 0, 12, 10, 10, 35)])
    assert bad(load([TOP], [BOTTOM]), part=gap).diagnostics[0].actual == 0
    # Material that does not touch a load region is not a source, however large.
    nowhere = load([P(100, 100, 100, 101, 101, 101)], [BOTTOM])
    assert bad(nowhere, part=box(0, 0, 0, 10, 20, 35)).diagnostics[0].actual == 0


# ---------------------------------------------------------------- enclosed faces, obstacles, region
def test_enclosed_faces_subset():
    open_top = box(-6, -6, -6, 6, 6, 6) - box(-5, -5, -5, 5, 5, 7)
    check = {"type": "enclosed", "region": P(-5, -5, -5, 5, 5, 5), "bodies": ["box"]}
    bad(check, box=open_top)
    ok({**check, "faces": ["-x", "+x", "-y", "+y", "-z"]}, box=open_top)
    d = bad({**check, "faces": ["+z"]}, box=open_top).diagnostics[0]
    assert "+z" in d.message and d.actual == 1


def test_insertion_obstacle_regions():
    check = {
        "type": "insertion", "mover": P(-1, -1, 0, 1, 1, 2), "direction": (0, 0, 1),
        "travel": 10, "obstacles": [], "obstacle_regions": [P(5, 5, 0, 6, 6, 20)],
    }
    ok(check)
    wall = {**check, "obstacle_regions": [P(-5, -5, 8, 5, 5, 9)]}
    d = bad(wall).diagnostics[0]
    assert "fixed box" in d.message and d.location[2] == pytest.approx(8.5, abs=0.6)
    d = bad({**wall, "obstacles": ["part"]}, part=box(20, 20, 0, 22, 22, 2)).diagnostics[0]
    assert "fixed box" in d.message and "'part'" not in d.message


def test_section_area_region():
    # Two bars; only the one inside the region counts.
    part = box(0, 0, 0, 10, 10, 10) + box(20, 0, 0, 40, 10, 10) + box(10, 4, 0, 20, 6, 2)
    check = {"type": "section_area", "axis": "z", "lo": 5, "hi": 5, "min_area": 99}
    left = P(-1, -1, 0, 11, 11, 10)
    ok({**check, "region": left}, part=part)
    d = bad({**check, "region": left, "min_area": 150}, part=part).diagnostics[0]
    assert d.actual == pytest.approx(100) and "inside the box" in d.message
    ok({**check, "min_area": 150}, part=part)
    ok({**check, "lo": 0, "hi": 10, "region": left}, part=part)
    assert bad({**check, "region": P(100, 0, 0, 110, 10, 10)}, part=part).diagnostics[0].actual == 0


# ---------------------------------------------------------------- seat: slivers and clearance
def sliver(height, fraction=0.03):
    """A thin wedge of the annulus standing on the seat, `fraction` of its area."""
    ring = cyl(0, 0, 5, 5 + height, 7) - cyl(0, 0, 5, 5 + height, 4.8)
    wedge = Solid.make_cylinder(5, height, Plane(origin=(0, 0, 5)), 360 * fraction)
    return ring & wedge


@pytest.mark.parametrize("end", [5.1, 12, 60])
def test_seat_clean_with_little_or_much_travel(end):
    assert ok({**SEAT, "end": (0, 0, end)}, part=WALL).metrics["c"] == pytest.approx(4)


@pytest.mark.parametrize("end", [8, 12, 60, 300])
def test_seat_sliver_is_not_diluted_by_a_long_tube(end):
    d = bad({**SEAT, "end": (0, 0, end)}, part=WALL + sliver(2)).diagnostics[0]
    assert "not one flat face" in d.message, d.message


def test_seat_max_above_is_used():
    ok({**SEAT, "max_above": 0.05}, part=WALL + sliver(2))


def test_seat_clear_diameter():
    check = {**SEAT, "clear_diameter": 10}
    ok(check, part=WALL)
    # A boss that stays outside the seat ring but inside the tool column.
    boss = box(4, -2, 5, 7, 2, 9)
    ok(SEAT, part=WALL + boss)
    d = bad(check, part=WALL + boss).diagnostics[0]
    assert "obstructed" in d.message and d.location[0] > 4
    ok({**check, "clear_diameter": 7.5}, part=WALL + boss)


# ---------------------------------------------------------------- passage separation
def straight(y0, bore=8, outer_cut=True):
    """A 40 x 30 x 30 block, bore along x at y=0 z=15, with the +y/+z edge region notched away
    from y0 on, so the inside corner of the notch is near the bore."""
    part = box(-20, -15, 0, 20, 15, 30) - Pos(0, 0, 15) * Rot(0, 90, 0) * Cylinder(bore / 2, 40)
    return part - box(-8, y0, y0 + 15, 8, 16, 31) if outer_cut else part


SEPARATED = {
    "type": "passage", "min_bore": 6, "min_separation": 2.5,
    "ports": [
        {"name": "A", "center": (-20, 0, 15), "outward": (-1, 0, 0), "diameter": 8},
        {"name": "B", "center": (20, 0, 15), "outward": (1, 0, 0), "diameter": 8},
    ],
}


def test_passage_separation_thin_diagonal_to_a_corner():
    corner = (4 + 1.7) / math.sqrt(2)  # inside corner 1.7 mm from the bore, along the diagonal
    part = straight(corner)
    d = bad(SEPARATED, part=part).diagnostics[0]
    assert d.actual == pytest.approx(1.7, abs=0.01) and d.location is not None
    assert d.location[1] > 2 and d.location[2] > 17 and "1.70 mm" in d.message
    ok({**SEPARATED, "min_separation": None}, part=part)
    ok({**SEPARATED, "min_separation": 1.6}, part=part)


def test_passage_separation_well_buried():
    ok(SEPARATED, part=straight(0, outer_cut=False))
    ok(SEPARATED, part=straight(8))
    # The rim of an 8 mm port under a 15 mm cap is about 3.5 mm from the outside.
    ok({**SEPARATED, "min_separation": 3.45}, part=straight(0, outer_cut=False))


def test_passage_separation_counts_bolt_holes_as_outside():
    part = straight(0, outer_cut=False)
    d = bad(SEPARATED, part=part - cyl(0, 7, 0, 30, 4)).diagnostics[0]
    assert d.actual == pytest.approx(1, abs=0.01)
    # A blind hole beside a port, cut off from the rest of the outside by the port cap.
    blind = Pos(-17, 6.5, 15) * Rot(0, 90, 0) * Cylinder(1.5, 6)
    d = bad(SEPARATED, part=part - blind).diagnostics[0]
    assert d.actual == pytest.approx(1, abs=0.01)


# ---------------------------------------------------------------- contained
CONTAINED = {"type": "contained", "bodies": ["box"], "region": P(-5, -5, -5, 5, 5, 5), "ball": 3}
SHELL = box(-7, -7, -7, 7, 7, 7) - box(-5, -5, -5, 5, 5, 5)


def test_contained_closed_box_and_narrow_slot():
    assert ok(CONTAINED, box=SHELL).metrics["c"] == 0
    ok(CONTAINED, box=SHELL - box(-0.5, -4, 4, 0.5, 4, 8))
    ok({**CONTAINED, "bodies": ["box", "lid"]}, box=SHELL - box(-7, -7, 5, 7, 7, 8),
       lid=box(-7, -7, 5, 7, 7, 7))


def test_contained_hole_lets_ball_out():
    d = bad(CONTAINED, box=SHELL - cyl(0, 0, 4, 8, 5)).diagnostics[0]
    assert "not contained" in d.message and d.location[2] == pytest.approx(5, abs=0.6)
    assert abs(d.location[0]) < 1.5 and abs(d.location[1]) < 1.5


# ---------------------------------------------------------------- stiffness
def stiff(clamp, loads, **kw):
    return {
        "type": "stiffness", "clamps": [clamp], "loads": loads, "force": 10,
        "youngs_modulus": 2000, "poissons_ratio": 0.0, "max_deflection": 4, **kw,
    }


BEAM = box(0, 0, 0, 40, 4, 6)
CANTILEVER = stiff(P(-1, -1, -1, 0, 5, 7), [P(40, -1, -1, 41, 5, 7)])


def test_stiffness_cantilever_matches_beam_theory():
    check = HardenedContract(task="t", checks=[{"name": "c", **CANTILEVER}]).checks[0]
    deflection, _ = hardened._deflections(check, BEAM)
    shear = 10 * 40 / (5 / 6 * 1000 * 24)
    assert deflection[0, 2] == pytest.approx(10 * 40**3 / (3 * 2000 * 4 * 6**3 / 12) + shear, rel=0.1)
    weak = 10 * 40**3 / (3 * 2000 * 6 * 4**3 / 12) + shear
    assert deflection[0, 1] == pytest.approx(weak, rel=0.1)
    assert ok(CANTILEVER, part=BEAM).metrics["c"] == deflection.max()
    d = bad({**CANTILEVER, "max_deflection": 1}, part=BEAM).diagnostics[0]
    assert "along y" in d.message and d.location[0] == pytest.approx(40)


def test_stiffness_block_passes_and_folded_spring_fails():
    check = stiff(P(-1, -1, -1, 21, 11, 0), [P(-1, -1, 20, 21, 11, 21)], max_deflection=0.1)
    ok(check, part=box(0, 0, 0, 20, 10, 20))
    spring = box(0, 0, 0, 20, 10, 2)
    for k in range(3):
        x = (18, 20) if k % 2 == 0 else (0, 2)
        spring += box(x[0], 0, 2 + 6 * k, x[1], 10, 6 + 6 * k)  # post at alternate ends
        spring += box(0, 0, 6 + 6 * k, 20, 10, 8 + 6 * k)
    d = bad(check, part=spring).diagnostics[0]
    assert d.actual > 0.1 and "deflection" in d.message


@pytest.mark.parametrize(
    "load_region, part, word",
    [
        (P(49, -1, -1, 51, 5, 7), Compound([BEAM, box(45, 0, 0, 50, 4, 6)]), "not connected"),
        (P(60, 0, 0, 61, 4, 6), BEAM, "no material"),
    ],
    ids=["detached", "empty"],
)
def test_stiffness_load_not_held(load_region, part, word):
    report = bad({**CANTILEVER, "loads": [load_region]}, part=part)
    assert word in report.diagnostics[0].message and "c" not in report.metrics


def test_stiffness_clamp_problems():
    assert "clamp" in bad({**CANTILEVER, "clamps": [P(90, 0, 0, 91, 1, 1)]}, part=BEAM).diagnostics[0].message
    line = bad({**CANTILEVER, "clamps": [P(0, -1, 0, 0, 5, 0)]}, part=BEAM)
    assert "swing" in line.diagnostics[0].message


def test_stiffness_solver_failure_is_not_a_pass(monkeypatch):
    monkeypatch.setattr(hardened, "cg", lambda A, b, **k: (b * 0, 1))
    d = bad(CANTILEVER, part=BEAM).diagnostics[0]
    assert "did not converge" in d.message
