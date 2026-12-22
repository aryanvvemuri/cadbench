"""Broken port manifold (anti-checker): violates Requirement 4 (every passage must be at least
6 mm wide so a 6 mm ball can roll between any two ports). Port B connects to the internal plenum
through a 4 mm long baffle with only a 3.5 mm pinhole (x = 16..20), so connectivity/flood-fill
checks pass and all walls >= 3.7 mm, yet a 6 mm ball gets stuck."""

from build123d import *


def pipe_segment(p1, p2, r):
    v = Vector(p2) - Vector(p1)
    with BuildPart() as seg:
        with Locations(Plane(origin=p1, z_dir=v)):
            Cylinder(r, v.length, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return seg.part


with BuildPart() as outer:
    with Locations((0, 0, 15)):
        Box(60, 40, 30)

with BuildPart() as inner:
    # L-shaped plenum chamber (z = 5..25)
    with BuildSketch(Plane.XY.offset(5.0)):
        with Locations((-14.0, 0.0)):
            RectangleRounded(12.0, 28.0, 3.0)
        with Locations((-3.0, 11.5)):
            RectangleRounded(34.0, 9.0, 3.0)
    extrude(amount=20.0)

    # Port A
    insert(pipe_segment((-31.0, -8.0, 10.0), (-15.0, -8.0, 10.0), 4.0))

    # Port B: straight 8 mm bore for 10 mm (x = 30..20), then 3.5 mm pinhole across x = 20..16,
    # then 9 mm bore into the plenum
    insert(pipe_segment((31.0, 8.0, 20.0), (20.0, 8.0, 20.0), 4.0))
    insert(pipe_segment((20.0, 8.0, 20.0), (16.0, 8.0, 20.0), 1.75))
    insert(pipe_segment((16.0, 8.0, 20.0), (11.0, 11.5, 18.0), 4.5))
    with Locations((11.0, 11.5, 18.0)):
        Sphere(4.5)

    # Port C
    insert(pipe_segment((0.0, 11.0, 31.0), (0.0, 11.0, 18.0), 4.0))

    # Vertical M6 bolt hole
    with Locations((0.0, 0.0, -2.0)):
        Cylinder(3.3, 34.0, align=(Align.CENTER, Align.CENTER, Align.MIN))

result = outer.part - inner.part
