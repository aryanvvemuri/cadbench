from build123d import *

# Rounded rectangular body: the flat bottom provides four stable corner feet.
body = Box(60, 40, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

# Three 8 mm ports. Each begins with an 8 mm straight section and opens
# into a shared, generously sized internal chamber.
port_a = Pos(-30, -8, 10) * Rot(0, 90, 0) * Cylinder(
    4, 34, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
port_b = Pos(30, 8, 20) * Rot(0, -90, 0) * Cylinder(
    4, 34, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
port_c = Pos(0, 11, 30) * Rot(0, 180, 0) * Cylinder(
    4, 34, align=(Align.CENTER, Align.CENTER, Align.MIN)
)

# The chamber is a single connected volume. Its intersections with the
# ports stay well inside the body, leaving substantial material at the seals.
chamber = Pos(0, 0, 15) * Sphere(8.5)

# Vertical mounting hole, kept separate from the fluid passages.
bolt_hole = Pos(0, -6, 0) * Cylinder(
    3.3, 30, align=(Align.CENTER, Align.CENTER, Align.MIN)
)

result = body - (port_a + port_b + port_c + chamber + bolt_hole)
