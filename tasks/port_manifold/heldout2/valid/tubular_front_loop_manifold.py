"""Valid three-port manifold 2: tubular pipe-sleeve manifold on a base plinth.

Cylindrical 15 mm-outer-diameter pipe sleeves with spherical joints sit on a
5 mm base plinth and connect Port A around the -y/+x side of the M6 bolt boss
to Port B and Port C, with cylindrical flat-faced port bosses.
"""

from build123d import *


def pipe_seg(p1, p2, r):
    v = Vector(p2) - Vector(p1)
    return Plane(origin=p1, z_dir=v) * Cylinder(
        r, v.length, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )


base_plinth = Pos(0, 0, 2.5) * Box(52, 32, 5)
bolt_boss = Pos(0, 0, 5) * Cylinder(7.5, 10)
port_a_boss = Plane(origin=(-30, -8, 10), z_dir=(1, 0, 0)) * Cylinder(
    8.0, 10, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
port_b_boss = Plane(origin=(30, 8, 20), z_dir=(-1, 0, 0)) * Cylinder(
    8.0, 10, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
port_c_col = Pos(0, 11, 15) * Cylinder(7.6, 30)

outer_ab = [
    (-20, -8, 10),
    (-12, -12, 11),
    (14, -12, 13),
    (14, 8, 20),
    (20, 8, 20),
]
outer = base_plinth + bolt_boss + port_a_boss + port_b_boss + port_c_col
for p in outer_ab:
    outer = outer + Pos(p) * Sphere(7.5)
for p1, p2 in zip(outer_ab, outer_ab[1:]):
    outer = outer + pipe_seg(p1, p2, 7.5)

outer_c = [(0, 11, 20), (14, 11, 20), (14, 8, 20)]
for p in outer_c[:2]:
    outer = outer + Pos(p) * Sphere(7.5)
for p1, p2 in zip(outer_c, outer_c[1:]):
    outer = outer + pipe_seg(p1, p2, 7.5)

bore_ab = [
    (-32, -8, 10),
    (-20, -8, 10),
    (-12, -12, 11),
    (14, -12, 13),
    (14, 8, 20),
    (32, 8, 20),
]
bore = pipe_seg(bore_ab[0], bore_ab[1], 4.0)
for i in range(1, len(bore_ab) - 1):
    bore = bore + Pos(bore_ab[i]) * Sphere(4.0) + pipe_seg(bore_ab[i], bore_ab[i + 1], 4.0)

bore_c = [(0, 11, 32), (0, 11, 20), (14, 11, 20), (14, 8, 20)]
for i in range(len(bore_c) - 1):
    bore = bore + pipe_seg(bore_c[i], bore_c[i + 1], 4.0)
    if i > 0:
        bore = bore + Pos(bore_c[i]) * Sphere(4.0)

bolt_hole = Pos(0, 0, 15) * Cylinder(3.3, 34)

result = outer - bore - bolt_hole
