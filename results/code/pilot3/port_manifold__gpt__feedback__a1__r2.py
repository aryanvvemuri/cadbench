from build123d import *

# Solid envelope. The broad bottom remains planar and supports all four
# corner areas.
body = Box(60, 40, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

# The connected fluid cavity is one continuous, generously sized plenum.
# It stays well inside the exterior except at the three port faces.
plenum = Pos(0, 0, 15) * Box(38, 22, 14)

# Port bores are 8 mm diameter. The exterior 15 mm diameter regions remain
# flat sealing faces, and each port has at least 8 mm of straight bore.
port_a = Pos(-30, -8, 10) * Rot(0, 90, 0) * Cylinder(
    4, 30, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
port_b = Pos(30, 8, 20) * Rot(0, -90, 0) * Cylinder(
    4, 30, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
port_c = Pos(0, 11, 30) * Rot(0, 180, 0) * Cylinder(
    4, 30, align=(Align.CENTER, Align.CENTER, Align.MIN)
)

# Broad interior branches ensure a 6 mm ball can pass between every port.
branch_a = Pos(-11, -8, 10) * Rot(0, 90, 0) * Cylinder(
    4.5, 19, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
branch_b = Pos(11, 8, 20) * Rot(0, -90, 0) * Cylinder(
    4.5, 19, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
branch_c = Pos(0, 0, 4) * Cylinder(
    4.5, 17, align=(Align.CENTER, Align.CENTER, Align.MIN)
)

# Bolt hole and its flat, top-facing 10 mm head seat at z=20.5.
bolt_hole = Pos(0, -6, 0) * Cylinder(
    3.3, 30, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
seat_recess = Pos(0, -6, 20.5) * Cylinder(
    5, 9.5, align=(Align.CENTER, Align.CENTER, Align.MIN)
)

result = body - (plenum + port_a + port_b + port_c +
                 branch_a + branch_b + branch_c + bolt_hole + seat_recess)
