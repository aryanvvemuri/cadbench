import numpy as np
import pytest
from build123d import (
    Box, Compound, Cylinder, Plane, Pos, Solid, Sphere, Torus, Vector, export_brep, export_step,
)

from cadbench import geometry as g
from cadbench.schemas import Box as BoxP
from cadbench.schemas import Cylinder as CylP
from cadbench.schemas import Tube as TubeP


def test_load_step_roundtrip_and_errors(tmp_path):
    path = tmp_path / "a.step"
    export_step(Box(2, 3, 4), path)
    assert g.load_step(path).volume == pytest.approx(24)
    bad = tmp_path / "bad.step"
    bad.write_text("not a step file")
    with pytest.raises(ValueError):
        g.load_step(bad)
    with pytest.raises(ValueError):
        g.load_step(tmp_path / "missing.step")


def test_load_brep_roundtrip(tmp_path):
    path = tmp_path / "a.brep"
    export_brep(Box(2, 3, 4), str(path))
    assert g.load_step(path).volume == pytest.approx(24)


@pytest.mark.parametrize(
    "prim",
    [
        BoxP(min=(1, 2, 3), max=(4, 6, 8)),
        CylP(start=(1, 1, 1), end=(5, 4, 9), diameter=3),
        TubeP(start=(0, 5, 0), end=(0, -5, 0), inner_diameter=2, outer_diameter=6),
    ],
)
def test_primitives_match_analytic_volume(prim):
    solid = g.make_primitive(prim)
    assert solid.volume == pytest.approx(g.primitive_volume(prim), rel=1e-6)
    if prim.kind != "box":
        middle = (np.array(prim.start) + np.array(prim.end)) / 2
        assert np.allclose(tuple(solid.center()), middle, atol=1e-6)


def test_overlap():
    a = Box(10, 10, 10)
    volume, centre = g.overlap(a, Pos(8, 0, 0) * Box(10, 10, 10))
    assert volume == pytest.approx(200)
    assert centre == pytest.approx((4, 0, 0))
    assert g.overlap(a, Pos(10, 0, 0) * Box(10, 10, 10)) == (0.0, None)  # face contact
    assert g.overlap(a, Pos(10, 10, 0) * Box(10, 10, 10)) == (0.0, None)  # edge contact
    assert g.overlap(a, Pos(50, 0, 0) * Box(10, 10, 10)) == (0.0, None)
    assert g.overlap(a, a)[0] == pytest.approx(1000)  # fully coplanar
    assert g.overlap(a, Box(2, 2, 2))[0] == pytest.approx(8)
    pieces = Compound([Pos(-4, 0, 0) * Box(2, 2, 2), Pos(4, 0, 0) * Box(2, 2, 2)])
    assert g.overlap(a, pieces)[0] == pytest.approx(16)


def test_overlap_raises_on_silently_empty_boolean(monkeypatch):
    real = g.boolean
    far = (Pos(100, 0, 0) * Box(1, 1, 1)).wrapped

    def lying(op, a, b, label):
        # A kernel that answers "nothing in common" for two overlapping boxes.
        return real(op, a, far if label == "common" else b, label)

    monkeypatch.setattr(g, "boolean", lying)
    with pytest.raises(g.GeometryError):
        g.overlap(Box(10, 10, 10), Pos(5, 0, 0) * Box(10, 10, 10))


def test_validity_errors():
    assert g.validity_errors(Box(5, 5, 5)) == []
    assert g.validity_errors(Box(10, 10, 10) - Box(4, 4, 4)) == []  # enclosed cavity is valid
    overlapping = Compound([Box(5, 5, 5), Pos(2, 0, 0) * Box(5, 5, 5)])
    assert "overlap" in g.validity_errors(overlapping)[0]
    assert g.validity_errors(Compound([Box(5, 5, 5).faces()[0]]))


def test_min_distance():
    a = Box(10, 10, 10)
    d, p = g.min_distance(a, Pos(12, 0, 0) * Box(10, 10, 10))
    assert d == pytest.approx(2) and p[0] == pytest.approx(5)
    assert g.min_distance(a, Pos(5, 0, 0) * Box(10, 10, 10))[0] == 0
    assert g.min_distance(a, Box(2, 2, 2))[0] == 0  # contained
    assert g.min_distance(Box(2, 2, 2), a)[0] == 0


def test_section_area_and_translated():
    part = Box(20, 20, 10) - Cylinder(4, 10)
    assert g.section_area(part, "z", 0) == pytest.approx(400 - np.pi * 16)
    assert g.section_area(part, "z", 30) == 0
    moved = g.translated(part, (0, 0, 30))
    assert g.section_area(moved, "z", 30) == pytest.approx(400 - np.pi * 16)
    assert g.section_area(part, "z", 30) == 0  # the original is not moved


@pytest.mark.parametrize(
    "shape",
    [Box(10, 10, 10) - Cylinder(3, 10), Sphere(5), Torus(8, 2), Box(10, 10, 10) - Sphere(3)],
)
def test_to_mesh_watertight_and_outward(shape):
    mesh = g.to_mesh(shape)
    assert mesh.is_watertight
    assert mesh.volume == pytest.approx(shape.volume, rel=0.02)


def test_thinnest_wall_finds_small_tab():
    part = Box(60, 60, 20) + Pos(0, 0, 11.5) * Box(0.5, 3, 3)
    thickness, where = g.thinnest_wall(g.to_mesh(part), samples=200)
    assert thickness == pytest.approx(0.5, abs=1e-3)
    assert where[2] > 10


def test_thinnest_wall_ignores_sharp_edges_and_is_deterministic():
    mesh = g.to_mesh(Box(10, 12, 14))
    assert g.thinnest_wall(mesh, 500)[0] == pytest.approx(10, abs=1e-3)
    assert g.thinnest_wall(mesh, 500) == g.thinnest_wall(mesh, 500)


def test_thinnest_wall_ignores_sliver_triangles_at_tangent_joints():
    """A ball joint of the same radius as its rods meshes into slivers with garbage normals,
    which once reported a 1.9 mm wall on a part whose walls are all at least 2.5 mm."""

    def rod(p, q):
        p, q = Vector(p), Vector(q)
        return Solid.make_cylinder(4, (q - p).length, Plane(origin=p, z_dir=(q - p).normalized()))

    part = Pos(0, 0, 15) * Box(60, 40, 30) - Pos(0, 0, 15) * Cylinder(3.3, 32)
    routes = [
        [(-30, -8, 10), (-16, -8, 10), (-16, 11, 15), (0, 11, 15)],
        [(30, 8, 20), (16, 8, 20), (16, 11, 15), (0, 11, 15)],
        [(0, 11, 30), (0, 11, 15)],
    ]
    for points in routes:
        for a, b in zip(points, points[1:]):
            part -= rod(a, b)
        for joint in points[1:]:
            part -= Pos(*joint) * Sphere(4)
    assert g.thinnest_wall(g.to_mesh(part, 0.02, 0.15), 20000)[0] > 2.45


def test_rays_hit():
    meshes = [g.to_mesh(Box(2, 2, 2)), g.to_mesh(Pos(10, 0, 0) * Box(2, 2, 2))]
    origins = np.array([[-5, 0.1, 0.2], [5, 0.1, 0.2], [5, 0.1, 0.2]])
    directions = np.array([[1, 0, 0], [1, 0, 0], [0, 0, 1]])
    assert g.rays_hit(meshes, origins, directions).tolist() == [True, True, False]


@pytest.mark.parametrize("shift", [0.25137, 0.25, 0.0])
def test_voxelize_volume_with_cavity(shift):
    # x and y share one grid, so rays run exactly along face diagonals (and, at 0, box edges).
    part = Box(10, 10, 10) - Box(4, 4, 4)
    axis = np.arange(-6, 6, 0.5) + shift
    inside = g.voxelize(g.to_mesh(part), [axis, axis, axis])
    # With shift 0 points lie on the faces, which may go to either side; columns stay sane.
    assert inside.sum() * 0.125 == pytest.approx(1000 - 64, rel=0.2 if shift == 0 else 1e-6)


def test_section_window():
    part = Box(20, 20, 20)
    assert g.section_area(part, "z", 1.0, ((-5, -5, -99), (0, 15, 99))) == pytest.approx(75)
    assert g.section_area(part, "x", 1.0, ((-99, 8, 8), (99, 50, 50))) == pytest.approx(4)
    assert g.section_area(part, "z", 1.0, ((30, 30, -99), (40, 40, 99))) == pytest.approx(0)


def test_open_mesh_is_retried_finer(monkeypatch):
    real, seen = g._mesh, []

    def flaky(shape, linear, angular, weld):
        seen.append(linear)
        if linear > 0.015:
            raise g.MeshingError("open")
        return real(shape, linear, angular, weld)

    monkeypatch.setattr(g, "_mesh", flaky)
    assert g.to_mesh(Box(2, 2, 2)).is_watertight and seen == [0.05, 0.02, 0.01]

    def broken(shape, linear, angular, weld):
        raise g.MeshingError("open")

    monkeypatch.setattr(g, "_mesh", broken)
    with pytest.raises(g.MeshingError):
        g.to_mesh(Box(2, 2, 2))


@pytest.mark.parametrize("width, thin", [(0.3, False), (3.0, True)])
def test_tiny_sliver_is_not_a_wall(width, thin):
    # a 0.5 mm thick fin standing 0.5 mm proud: thin area is 0.8 mm^2 at 0.3 wide (all four
    # sides) and 3 mm^2 at 3 wide (two sides)
    part = Box(20, 20, 20) + Pos(0, 0, 10.15) * Box(0.5, width, 0.7)
    mesh = g.to_mesh(part, 0.02, 0.15)
    assert g.thinnest_wall(mesh, 20000)[0] < 0.6
    assert (g.thinnest_wall(mesh, 20000, min_area=1.0)[0] < 0.6) is thin
