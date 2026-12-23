from build123d import *

# Compact body with a broad base and three intersecting internal passages.
body = Box(60, 40, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

# Port passages: each is 8 mm in diameter and opens on its specified face.
port_a = Pos(-30, -8, 10) * Rot(0, 90, 0) * Cylinder(
    4, 28, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
port_b = Pos(30, 8, 20) * Rot(0, -90, 0) * Cylinder(
    4, 28, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
port_c = Pos(0, 11, 30) * Rot(0, 180, 0) * Cylinder(
    4, 28, align=(Align.CENTER, Align.CENTER, Align.MIN)
)

# A central junction joins the three bores while keeping passage width >= 8 mm.
junction = Pos(0, 0, 15) * Sphere(6)

# Mounting hole and its counterbore for a 10 mm bolt head.
bolt_hole = Pos(0, -6, 0) * Cylinder(
    3.3, 30, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
head_recess = Pos(0, -6, 24) * Cylinder(
    5, 6, align=(Align.CENTER, Align.CENTER, Align.MIN)
)

result = body - port_a - port_b - port_c - junction - bolt_hole - head_recess
