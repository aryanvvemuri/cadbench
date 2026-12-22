"""Broken three-port manifold 1 (honest engineering mistake): pinched branch bore.

Breaks Requirement 4 (every passage must be at least 6 mm wide so a 6 mm ball
can roll between any two ports). All three external ports are 8 mm diameter and
straight for at least 10 mm, and all three connect, but the internal branch
leading to Port B narrows to 4.5 mm diameter (radius 2.25 mm).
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

# Valid 8 mm bores for Port A, Port C, and the first 10 mm of Port B
bore = (
    pipe_seg((-32, -8, 10), (-14, -8, 10), 4.0)
    + Pos(-14, -8, 10) * Sphere(4.0)
    + pipe_seg((-14, -8, 10), (-14, 11, 15), 4.0)
    + Pos(-14, 11, 15) * Sphere(4.0)
    + pipe_seg((-14, 11, 15), (0, 11, 15), 4.0)
    + Pos(0, 11, 15) * Sphere(4.0)
    + pipe_seg((0, 11, 32), (0, 11, 15), 4.0)
    + pipe_seg((20, 8, 20), (32, 8, 20), 4.0)
    # Undersized 4.5 mm connecting branch to Port B
    + pipe_seg((0, 11, 15), (15, 11, 20), 2.25)
    + Pos(15, 11, 20) * Sphere(2.25)
    + pipe_seg((15, 11, 20), (20, 8, 20), 2.25)
    + Pos(20, 8, 20) * Sphere(2.25)
)

bolt_hole = Pos(0, 0, 15) * Cylinder(3.3, 34)

result = outer - bore - bolt_hole
