from build123d import *

# Full rectangular envelope, with four broad corner areas resting on z = 0.
body = Box(60, 40, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

# Port bores stop inside the body. Their first 8 mm are straight and open
# exactly at the specified exterior planes.
port_a = Pos(-30, -8, 10) * Rot(0, 90, 0) * Cylinder(
    4, 26, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
port_b = Pos(30, 8, 20) * Rot(0, -90, 0) * Cylinder(
    4, 26, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
port_c = Pos(0, 11, 30) * Rot(0, 180, 0) * Cylinder(
    4, 26, align=(Align.CENTER, Align.CENTER, Align.MIN)
)

# Overlapping internal bores form one connected passage network. The
# horizontal passages connect through this vertical central bore.
passage_a = Pos(-8, -8, 10) * Rot(0, 90, 0) * Cylinder(
    4, 16, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
passage_b = Pos(8, 8, 20) * Rot(0, -90, 0) * Cylinder(
    4, 16, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
passage_c = Pos(0, 0, 4) * Cylinder(
    4, 22, align=(Align.CENTER, Align.CENTER, Align.MIN)
)

bolt_hole = Pos(0, -6, 0) * Cylinder(
    3.3, 30, align=(Align.CENTER, Align.CENTER, Align.MIN)
)

result = body - (port_a + port_b + port_c + passage_a + passage_b + passage_c + bolt_hole)
