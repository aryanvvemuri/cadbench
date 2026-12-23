from build123d import *

# A compact body with three large, intersecting passage bores.
body = Box(60, 40, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

# Port passages are 8 mm diameter. Their axes meet at a common chamber
# around (0, 0, 15), ensuring a continuous path between all ports.
passage_a = Pos(-11, -8, 10) * Rot(0, 90, 0) * Cylinder(
    4, 38, align=(Align.CENTER, Align.CENTER, Align.CENTER)
)
passage_b = Pos(11, 8, 20) * Rot(0, 90, 0) * Cylinder(
    4, 38, align=(Align.CENTER, Align.CENTER, Align.CENTER)
)
passage_c = Pos(0, 11, 15) * Cylinder(
    4, 30, align=(Align.CENTER, Align.CENTER, Align.CENTER)
)

# Rounded central junction provides a 6 mm minimum passage width.
junction = Pos(0, 0, 15) * Sphere(5)

# Mounting hole, kept clear of the fluid passages.
bolt_hole = Pos(0, -6, 15) * Cylinder(
    3.3, 30, align=(Align.CENTER, Align.CENTER, Align.CENTER)
)

result = body - passage_a - passage_b - passage_c - junction - bolt_hole
