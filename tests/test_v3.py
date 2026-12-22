"""Version 3: nothing may hide between sampling points. Slits, contacts and openings of any size."""
import numpy as np
import pytest
from build123d import Box, Cylinder, Pos, Rot

from cadbench import geometry as g
from cadbench.checks import hardened
from cadbench.schemas import HardenedContract
from test_hardened import P, bad, box, cyl, ok

SRC, SNK = [P(-10, -10, 36, 10, 10, 40)], [P(-10, -10, 0, 10, 10, 4)]
FLOW = {"type": "load_path", "sources": SRC, "sinks": SNK, "lo": 8, "hi": 32, "cell": 0.5, "min_area": 380}


def slit_column(width, tilt=0.0, z=20.13, post=0.0):
    """20 x 20 x 40 column cut by a slit; a square post in one corner may bridge it."""
    column = box(-10, -10, 0, 10, 10, 40)
    cut = column - Pos(0, 0, z) * Rot(0, tilt, 0) * Box(60, 60, width)
    return cut + box(10 - post, 10 - post, 5, 10, 10, 35) if post else cut


@pytest.mark.parametrize("width", [0.001, 0.02, 0.12, 0.3, 0.7])
@pytest.mark.parametrize("tilt", [0, 7, 31, 45])
def test_load_path_sees_slits_of_any_width_and_tilt(width, tilt):
    part = slit_column(width, tilt, post=4)
    report = bad(FLOW, part=part)
    # The post carries 16 mm^2 (a little more where the tilted slit leaves it standing).
    assert report.metrics["c"] <= 45


def test_load_path_unchanged_without_slits():
    assert ok(FLOW, part=box(-10, -10, 0, 10, 10, 40)).metrics["c"] == pytest.approx(400, abs=1)


def stiff(limit):
    return {"type": "stiffness", "clamps": [P(-11, -11, -1, 11, 11, 2)], "loads": [P(-11, -11, 38, 11, 11, 41)],
            "force": 20, "youngs_modulus": 2000, "poissons_ratio": 0.35, "max_deflection": limit, "cell": 1.0}


@pytest.mark.parametrize("tilt", [0, 20, 45])
@pytest.mark.parametrize("width", [0.01, 0.12, 1.3])
def test_stiffness_sees_slits(width, tilt):
    whole = ok(stiff(1), part=box(-10, -10, 0, 10, 10, 40)).metrics["c"]
    cut = bad(stiff(1e-9), part=slit_column(width, tilt, post=4)).metrics["c"]
    assert cut > 8 * whole


def test_split_assembly_equals_plain_assembly():
    cells = np.argwhere(np.ones((3, 2, 2), bool))
    split = hardened._split_nodes(np.ones((3, 2, 2), bool), cells, (4, 3, 3))
    assert (split % 8 == 0).all()
    _, elements = np.unique(split, return_inverse=True)
    elements = elements.reshape(-1, 8)
    Ke = hardened._element_stiffness(1.0, 2000, 0.35)
    a, b = hardened._assemble(elements, 36, Ke), hardened._assemble_split(elements, 36, Ke)
    assert abs(a - b).max() < 1e-9


def test_cells_sharing_only_an_edge_are_not_joined():
    solid = np.zeros((2, 2, 1), bool)
    solid[0, 0, 0] = solid[1, 1, 0] = True
    ids = hardened._split_nodes(solid, np.argwhere(solid), (3, 3, 2))
    assert len(np.unique(ids)) == 16


GAP = {"type": "min_gap", "gap": 0.9}


@pytest.mark.parametrize("width", [0.002, 0.12, 0.85])
@pytest.mark.parametrize("tilt", [0, 12])
def test_min_gap_finds_slits(width, tilt):
    bad(GAP, part=slit_column(width, tilt, post=4))


def test_min_gap_allows_corners_cusps_and_wide_gaps():
    ok(GAP, part=slit_column(1.0, post=4))
    plate = box(-20, -20, 0, 20, 20, 5)
    ok(GAP, part=plate + Pos(0, 0, 10) * Rot(0, 90, 0) * Cylinder(5.2, 40))  # pipe lying on a plate
    ok(GAP, part=plate + Pos(0, 0, 9) * Rot(0, 90, 0) * Cylinder(5.2, 40))
    groove = Pos(0, 0, 5) * Rot(0, 45, 0) * Box(6, 60, 6)
    ok(GAP, part=box(-20, -20, 0, 20, 20, 5) - groove)
    ok(GAP, part=box(-10, -10, 0, 10, 10, 10) - cyl(0, 0, -1, 11, 1.2))


# ---------------------------------------------------------------- sliding
def rail_pair(bump=0.0, width=0.3):
    lid = box(0, -10, 5, 40, 10, 8)
    body = box(0, -10, 0, 40, 10, 4.8)
    if bump:
        body += box(35, -1, 4, 35 + width, 1, 5 + bump)
        lid -= box(34, -2, 4, 36 + width, 2, 6.5)  # a pocket, so closed they do not touch
    return {"lid": lid, "box": body}


SLIDE = {"type": "slide_clear", "mover": "lid", "obstacles": ["box"]}


def test_slide_clear_good():
    ok(SLIDE, **rail_pair())


@pytest.mark.parametrize("bump,width", [(0.1, 0.05), (0.1, 3), (0.4, 0.3)])
def test_slide_clear_finds_tiny_catches(bump, width):
    parts = rail_pair(bump, width)
    assert g.overlap(parts["lid"], parts["box"])[0] == 0
    bad(SLIDE, **parts)


def test_slide_clear_against_a_region():
    lid = box(0, -10, 5, 40, 10, 8)
    ok({"type": "slide_clear", "mover": "lid", "obstacle_regions": [P(0, -9, 0, 40, 9, 5)]}, lid=lid)
    bad({"type": "slide_clear", "mover": "lid", "obstacle_regions": [P(0, -9, 0, 40, 9, 5.1)]}, lid=lid)


# ---------------------------------------------------------------- balls: stated / harm limits
def shell_with(cutter):
    return {"part": box(-15, -15, -15, 15, 15, 15) - box(-11, -11, -11, 11, 11, 11) - cutter}


OUT = {"type": "contained", "bodies": ["part"], "region": P(-8, -8, -8, 8, 8, 8), "ball": 2.6, "cell": 0.2}


@pytest.mark.parametrize("seed", range(12))
def test_contained_guard_band(seed):
    rng = np.random.default_rng(seed)
    y, z, turn, lean = rng.uniform(-3, 3), rng.uniform(-3, 3), rng.uniform(0, 90), rng.uniform(-12, 12)
    for w, check in ((2.5, ok), (3.0, bad)):
        slot = Pos(13, y, z) * Rot(turn, 0, 0) * Rot(0, lean, 0) * Box(20, 9, w)
        check(OUT, **shell_with(slot))
        hole = Pos(13, y, z) * Rot(0, 90 + lean, 0) * Cylinder(w / 2, 20)
        check(OUT, **shell_with(hole))


def manifold(throat, kind, y=0.0, z=0.0):
    part = box(-20, -10, -10, 20, 10, 10) - Pos(0, y, z) * Rot(0, 90, 0) * Cylinder(4, 50)
    if kind == "knife":  # two cones meeting in a sharp ring
        from build123d import Cone
        ring = Pos(0, y, z) * Rot(0, 90, 0) * Cylinder(4.5, 3)
        ring -= Pos(-0.75, y, z) * Rot(0, 90, 0) * Cone(4.4, throat / 2, 1.5)
        ring -= Pos(0.75, y, z) * Rot(0, 90, 0) * Cone(throat / 2, 4.4, 1.5)
        return part + ring
    return part + (box(-3, -9, -9, 3, 9, 9) - Pos(0, y, z) * Rot(0, 90, 0) * Cylinder(throat / 2, 10))


def rolls(y, z):
    ports = [{"name": n, "center": (x, y, z), "outward": (d, 0, 0), "diameter": 8} for n, x, d in (("A", -20, -1), ("B", 20, 1))]
    return {"type": "ball_path", "ports": ports, "ball": 5.74, "cell": 0.15}


@pytest.mark.parametrize("seed", range(4))
def test_ball_path_guard_band(seed):
    y, z = np.random.default_rng(seed).uniform(-1, 1, 2)
    for kind in ("tube", "knife"):
        ok(rolls(y, z), part=manifold(6.0, kind, y, z))
        bad(rolls(y, z), part=manifold(5.4, kind, y, z))


# ---------------------------------------------------------------- thin walls without parallel faces
def test_min_wall_finds_ridged_walls():
    wall = {"type": "min_wall", "thickness": 3}
    frame = box(-20, -5, 0, -10, 5, 30) + box(10, -5, 0, 20, 5, 30)
    ok(wall, part=frame + box(-11, -1.6, 0, 11, 1.6, 30))
    ridged = box(-11, -0.4, 0, 11, 0.4, 30)  # 0.8 mm web, ridges steeper than 45 degrees
    for k in range(-10, 11):
        ridged += Pos(k, 0.35, 15) * Rot(0, 0, 45) * Box(0.7, 0.7, 30)
    bad(wall, part=frame + ridged)


def test_min_wall_allows_sharp_edges():
    from build123d import Polygon, extrude
    wedge = extrude(Polygon((0, 0), (30, 0), (15, 20), align=None), 20)  # 53 degree edges
    ok({"type": "min_wall", "thickness": 3}, part=wedge)


@pytest.mark.parametrize("seed", range(8))
def test_thin_reach_guard_band(seed):
    """Walls at the stated thickness pass at any angle; walls at 3/4 of it fail without help from rays."""
    turn = Rot(*np.random.default_rng(seed).uniform(0, 90, 3)) if seed else Rot(0, 0, 0)
    shift = Pos(*np.random.default_rng(seed + 50).uniform(0, 1, 3))
    check = HardenedContract(task="t", checks=[{"type": "min_wall", "name": "c", "thickness": 3}]).checks[0]
    for width, thin in ((3.0, False), (2.25, True)):
        part = shift * turn * (Box(width, 30, 20) + Pos(0, 17, 0) * Box(8, 8, 20))
        reach, _ = hardened._thin_reach(check, g.to_mesh(part))
        assert (reach > check.max_reach * 3) == thin, (width, reach)


def test_wavy_spline_faces_do_not_break_booleans():
    """The kernel's own volume of such a solid is about 1 % off, which used to look like a failed boolean."""
    import math

    from build123d import Line, Spline, Wire, extrude, make_face
    xs = [-30 + i for i in range(61)]
    wave = lambda x: 2.5 * math.cos(2 * math.pi * x / 12)
    front, back = (Spline(*[(x, wave(x) + d, 5) for x in xs]) for d in (4, 0))
    wall = extrude(make_face(Wire([front, Line(front @ 1, back @ 1), back, Line(back @ 0, front @ 0)])), amount=20, dir=(0, 0, 1))
    part = box(-32, -5, 0, 32, 20, 6) + wall
    ring = {"type": "region_solid", "region": {"kind": "tube", "start": (20, 12, 0), "end": (20, 12, 5), "inner_diameter": 4, "outer_diameter": 10}}
    ok(ring, part=part - cyl(20, 12, -1, 7, 4))
    bad(ring, part=part - cyl(20, 12, -1, 7, 6))


@pytest.mark.parametrize("angle", [35, 45, 60])
def test_min_wall_edges_are_not_walls(angle):
    import math

    from build123d import Polygon, extrude
    wedge = extrude(Polygon((0, 0), (40, 0), (40, 40 * math.tan(math.radians(angle))), (80, 0), align=None), 20)
    ok({"type": "min_wall", "thickness": 3}, part=wedge)


def test_min_wall_tapered_wall_is_a_wall():
    from build123d import Polygon, extrude
    wedge = extrude(Polygon((0, 0), (40, 0), (40, 8), align=None), 20)  # 11 degrees
    bad({"type": "min_wall", "thickness": 3}, part=wedge)


def test_mesh_where_curves_run_nearly_tangent(tmp_path):
    """Nodes of different curves lie closer than the usual weld distance here."""
    import runpy
    from pathlib import Path

    from build123d import export_step

    from cadbench import geometry as g
    code = Path(__file__).parents[1] / "tasks/port_manifold/heldout_g/valid/spline_pipes_into_bore.py"
    part = runpy.run_path(str(code))["result"]
    export_step(part, str(tmp_path / "part.step"))
    shape = g.load_step(tmp_path / "part.step")
    assert abs(g.to_mesh(shape, 0.02, 0.15).volume - part.volume) < 30


def test_grazing_passages_are_not_narrow():
    """Slivers along the line where two curved passages graze each other read as 0 mm wide."""
    import runpy
    from pathlib import Path

    from cadbench.grade import load_contracts
    task = Path(__file__).parents[1] / "tasks/port_manifold"
    part = runpy.run_path(str(task / "heldout_g/valid/spline_pipes_into_bore.py"))["result"]
    check = next(c for c in load_contracts("port_manifold")[1].checks if c.name == "passages")
    ok(check.model_dump(), part=part)


def test_truthlib_loads_brep(tmp_path, monkeypatch):
    from pathlib import Path

    from build123d import export_brep

    monkeypatch.syspath_prepend(str(Path(__file__).parents[1] / "tasks"))
    import _truthlib

    path = tmp_path / "part.brep"
    export_brep(Box(2, 3, 4), str(path))
    body = _truthlib.load(str(path))
    assert body.pieces == 1 and body.mesh.volume == pytest.approx(24)
