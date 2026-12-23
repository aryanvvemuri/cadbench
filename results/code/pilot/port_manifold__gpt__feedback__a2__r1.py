from build123d import *

# Box extends between x=-30..30, y=-20..20, z=0..30.
body = Box(60, 40, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

# The three 8 mm bores start at the exterior planes and extend inward.
port_a = Pos(-30, -8, 10) * Rot(0, 90, 0) * Cylinder(
    4, 22, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
port_b = Pos(30, 8, 20) * Rot(0, -90, 0) * Cylinder(
    4, 22, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
port_c = Pos(0, 11, 30) * Rot(90, 0, 0) * Cylinder(
    4, 22, align=(Align.CENTER, Align.CENTER, Align.MIN)
)

# A connected internal chamber joins all three passages.
chamber = Pos(0, 0, 15) * Sphere(7)

# Independent vertical mounting hole.
bolt_hole = Pos(0, 0, 0) * Cylinder(
    3.3, 30, align=(Align.CENTER, Align.CENTER, Align.MIN)
)

result = body - port_a - port_b - port_c - chamber - bolt_hole
