from build123d import *

# Rounded rectangular manifold body
body = Box(60, 40, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

# Each port has a 4 mm radius straight entry. The 6 mm radius internal
# bores extend from the entries and overlap in a central junction.
port_a = Pos(-30, -8, 10) * Cylinder(
    4, 8, rotation=(0, 90, 0),
    align=(Align.CENTER, Align.CENTER, Align.MIN)
)
port_b = Pos(30, 8, 20) * Cylinder(
    4, 8, rotation=(0, -90, 0),
    align=(Align.CENTER, Align.CENTER, Align.MIN)
)
port_c = Pos(0, 11, 30) * Cylinder(
    4, 8, rotation=(0, 180, 0),
    align=(Align.CENTER, Align.CENTER, Align.MIN)
)

passage_a = Pos(-22, -8, 10) * Cylinder(
    6, 24, rotation=(0, 90, 0),
    align=(Align.CENTER, Align.CENTER, Align.MIN)
)
passage_b = Pos(22, 8, 20) * Cylinder(
    6, 24, rotation=(0, -90, 0),
    align=(Align.CENTER, Align.CENTER, Align.MIN)
)
passage_c = Pos(0, 11, 22) * Cylinder(
    6, 8, rotation=(0, 180, 0),
    align=(Align.CENTER, Align.CENTER, Align.MIN)
)

junction = Pos(0, 0, 15) * Sphere(6.2)

bolt_bore = Cylinder(
    3.3, 30, align=(Align.CENTER, Align.CENTER, Align.MIN)
)

result = body - (
    port_a + port_b + port_c
    + passage_a + passage_b + passage_c + junction
    + bolt_bore
)
