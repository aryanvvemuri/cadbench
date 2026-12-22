"""Broken port manifold (anti-checker): violates Requirement 5 (no sealed empty pockets
anywhere). All three ports connect cleanly with >= 8 mm passages, >= 3.7 mm walls, and no
external leaks, but a completely sealed 10 x 8 x 8 mm void is hidden inside the (+x, -y) solid
corner (x = 10..20, y = -14..-6, z = 6..14), trapping uncured resin."""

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
    # Valid L-shaped plenum + 3 connected ports + M6 bolt hole
    with BuildSketch(Plane.XY.offset(5.0)):
        with Locations((-14.0, 0.0)):
            RectangleRounded(12.0, 28.0, 3.0)
        with Locations((-3.0, 11.5)):
            RectangleRounded(34.0, 9.0, 3.0)
    extrude(amount=20.0)

    insert(pipe_segment((-31.0, -8.0, 10.0), (-15.0, -8.0, 10.0), 4.0))
    insert(pipe_segment((31.0, 8.0, 20.0), (20.0, 8.0, 20.0), 4.0))
    with Locations((20.0, 8.0, 20.0)):
        Sphere(4.0)
    insert(pipe_segment((20.0, 8.0, 20.0), (11.0, 11.5, 18.0), 4.5))
    with Locations((11.0, 11.5, 18.0)):
        Sphere(4.5)
    insert(pipe_segment((0.0, 11.0, 31.0), (0.0, 11.0, 18.0), 4.0))

    with Locations((0.0, 0.0, -2.0)):
        Cylinder(3.3, 34.0, align=(Align.CENTER, Align.CENTER, Align.MIN))

    # Sealed internal void isolated in the (+x, -y) solid quadrant
    with Locations((15.0, -10.0, 10.0)):
        Box(10.0, 8.0, 8.0)

result = outer.part - inner.part
