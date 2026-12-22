"""Broken three-port manifold 3 (deceptive): internal passage grazes M6 bolt hole.

Breaks Requirements 5 and 6 (no leaks; bolt hole must be separate from the
passages). The horizontal gallery at y = 6.5, z = 15 (radius 4 mm) cuts 0.8 mm
into the 6.6 mm bolt hole (radius 3.3 mm) at x = 0. The remaining passage width
(y = 3.3..10.5, 7.2 mm) still lets a 6 mm ball pass and the bolt hole remains
straight and unobstructed, yet fluid leaks straight into the bolt hole.
"""

from build123d import *


def pipe_seg(p1, p2, r):
    v = Vector(p2) - Vector(p1)
    return Plane(origin=p1, z_dir=v) * Cylinder(
        r, v.length, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )


outer = Pos(0, 0, 15) * Box(60, 40, 30)

pts_ab = [
    (-32, -8, 10),
    (-14, -8, 10),
    (-14, 6.5, 15),
    (15, 6.5, 15),
    (15, 8, 20),
    (32, 8, 20),
]
bore = pipe_seg(pts_ab[0], pts_ab[1], 4.0)
for i in range(1, len(pts_ab) - 1):
    bore = bore + Pos(pts_ab[i]) * Sphere(4.0) + pipe_seg(pts_ab[i], pts_ab[i + 1], 4.0)

bore = (
    bore
    + pipe_seg((0, 11, 32), (0, 11, 15), 4.0)
    + Pos(0, 11, 15) * Sphere(4.0)
    + pipe_seg((0, 11, 15), (0, 6.5, 15), 4.0)
    + Pos(0, 6.5, 15) * Sphere(4.0)
)

bolt_hole = Pos(0, 0, 15) * Cylinder(3.3, 34)

result = outer - bore - bolt_hole
