"""Broken port manifold (honest engineering mistake): violates Requirements 5 and 6 (bolt hole
must be separate from the fluid passages; no leaks). Passages from Ports A, B, and C meet at
(0, 0, 15), and the vertical M6 bolt hole at (0, 0) cuts straight through the junction."""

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
    # Straight 8 mm entry sections
    insert(pipe_segment((-31.0, -8.0, 10.0), (-21.0, -8.0, 10.0), 4.0))
    insert(pipe_segment((31.0, 8.0, 20.0), (21.0, 8.0, 20.0), 4.0))
    insert(pipe_segment((0.0, 11.0, 31.0), (0.0, 11.0, 21.0), 4.0))

    # Mistake: all three branches converge directly at (0, 0, 15) right across the bolt axis
    center = (0.0, 0.0, 15.0)
    insert(pipe_segment((-21.0, -8.0, 10.0), center, 4.0))
    insert(pipe_segment((21.0, 8.0, 20.0), center, 4.0))
    insert(pipe_segment((0.0, 11.0, 21.0), center, 4.0))

    for pt in ((-21.0, -8.0, 10.0), (21.0, 8.0, 20.0), (0.0, 11.0, 21.0), center):
        with Locations(pt):
            Sphere(4.0)

    # Vertical M6 bolt hole through (0, 0) intersects the passage junction at z = 15
    with Locations((0.0, 0.0, -2.0)):
        Cylinder(3.3, 34.0, align=(Align.CENTER, Align.CENTER, Align.MIN))

result = outer.part - inner.part
