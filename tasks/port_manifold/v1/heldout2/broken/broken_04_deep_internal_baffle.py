"""Broken three-port manifold 4 (deceptive): deep internal plug blocks Port A.

Breaks Requirement 4 (all three ports must connect to each other). Port A runs
straight for 9 mm (>= 8 mm required) from x = -30 to x = -21, Port B and Port C
connect through 8 mm passages, all walls are >= 3 mm, and there are no leaks or
sealed pockets, but a 3 mm solid baffle wall from x = -21 to x = -18 isolates
Port A from the internal gallery.
"""

from build123d import *


def pipe_seg(p1, p2, r):
    v = Vector(p2) - Vector(p1)
    return Plane(origin=p1, z_dir=v) * Cylinder(
        r, v.length, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )


port_a_wing = Pos(-20, -8, 9) * Box(20, 16, 18)
left_bridge = Pos(-14.25, 2, 11.25) * Box(14.5, 28, 22.5)
rear_gallery = Pos(0.5, 11.25, 13.75) * Box(44, 15.5, 27.5)
port_b_wing = Pos(20, 8, 14) * Box(20, 16, 28)
port_c_tower = Pos(0, 11.25, 15) * Box(18, 15.5, 30)
bolt_boss = Pos(0, 0, 6) * Cylinder(7.5, 12)

outer = (
    port_a_wing
    + left_bridge
    + rear_gallery
    + port_b_wing
    + port_c_tower
    + bolt_boss
)

# Port A dead-ends at x = -21 (9 mm deep, >= 8 mm straight)
port_a_blind = pipe_seg((-32, -8, 10), (-21, -8, 10), 4.0)

# Internal gallery starts at (-14, -8, 10) with sphere reaching x = -18 (3 mm plug)
pts_bc = [
    (-14, -8, 10),
    (-14, 11, 15),
    (0, 11, 15),
    (15, 11, 20),
    (15, 8, 20),
    (32, 8, 20),
]
gallery = Pos(pts_bc[0]) * Sphere(4.0)
for i in range(len(pts_bc) - 1):
    gallery = gallery + pipe_seg(pts_bc[i], pts_bc[i + 1], 4.0)
    if i < len(pts_bc) - 2:
        gallery = gallery + Pos(pts_bc[i + 1]) * Sphere(4.0)

gallery = gallery + pipe_seg((0, 11, 32), (0, 11, 15), 4.0)
bolt_hole = Pos(0, 0, 15) * Cylinder(3.3, 34)

result = outer - port_a_blind - gallery - bolt_hole
