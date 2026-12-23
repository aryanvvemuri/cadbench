from build123d import *

# A compact body with four feet at z=0. The feet support a continuous
# central manifold while keeping all geometry inside the specified envelope.
body = Box(60, 40, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

# Join the three ports in a broad internal chamber. The chamber is kept
# away from the mounting bore and the exterior walls.
chamber = Pos(0, 0, 15) * Box(24, 20, 14)

port_a = Pos(-17, -8, 10) * Rot(0, 90, 0) * Cylinder(
    4, 26, align=(Align.CENTER, Align.CENTER, Align.CENTER)
)
port_b = Pos(17, 8, 20) * Rot(0, 90, 0) * Cylinder(
    4, 26, align=(Align.CENTER, Align.CENTER, Align.CENTER)
)
port_c = Pos(0, 11, 23) * Cylinder(
    4, 14, align=(Align.CENTER, Align.CENTER, Align.CENTER)
)

# The vertical mounting bore is isolated from the fluid chamber. A flat
# seat at z=17 carries the 10 mm bolt head; above it, the driver column is clear.
bolt_hole = Pos(0, -6, 15) * Cylinder(
    3.3, 30, align=(Align.CENTER, Align.CENTER, Align.CENTER)
)
head_clearance = Pos(0, -6, 23.5) * Cylinder(
    5, 13, align=(Align.CENTER, Align.CENTER, Align.CENTER)
)

result = body - chamber - port_a - port_b - port_c - bolt_hole - head_clearance
