"""Valid three-port manifold 1: stepped wing block with +y bypass gallery.

Sculpted multi-wing body around a lower central M6 bolt flange (z = 0..12),
routing Port A (-30, -8, 10) around the -x/+y side of the bolt hole to join
Port C (0, 11, 30) and Port B (30, 8, 20) through 8 mm bores with spheres at
every bend.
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
bolt_hole = Pos(0, 0, 15) * Cylinder(3.3, 34)

result = outer - bore - bolt_hole
