"""Broken three-port manifold 2 (deceptive): sealed internal void pocket.

Breaks Requirement 5 (no sealed empty pockets anywhere, which trap uncured
resin). All ports, sealing faces, 8 mm passages, 6 mm ball connectivity, M6
bolt hole, and >= 3 mm walls are completely valid, but an isolated 8 x 8 x 8 mm
sealed cavity is hidden inside the thick (+x, -y) solid corner.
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
    (-14, 11, 15),
    (0, 11, 15),
    (15, 11, 20),
    (15, 8, 20),
    (32, 8, 20),
]
bore = pipe_seg(pts_ab[0], pts_ab[1], 4.0)
for i in range(1, len(pts_ab) - 1):
    bore = bore + Pos(pts_ab[i]) * Sphere(4.0) + pipe_seg(pts_ab[i], pts_ab[i + 1], 4.0)

bore = bore + pipe_seg((0, 11, 32), (0, 11, 15), 4.0)

# Completely sealed pocket inside the (+x, -y) corner with >= 6 mm walls all around
sealed_pocket = Pos(18, -10, 10) * Box(8, 8, 8)
bolt_hole = Pos(0, 0, 15) * Cylinder(3.3, 34)

result = outer - bore - sealed_pocket - bolt_hole
