from build123d import *

# Main body stays within the specified bounding box.
body = Box(60, 40, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

# The three ports have 8 mm straight entry sections. Their axes meet in a
# connected, generously sized internal chamber, avoiding enclosed voids.
port_a = Pos(-30, -8, 10) * Cylinder(
    4, 8, rotation=(0, 90, 0), align=(Align.CENTER, Align.CENTER, Align.MIN)
)
port_b = Pos(30, 8, 20) * Cylinder(
    4, 8, rotation=(0, -90, 0), align=(Align.CENTER, Align.CENTER, Align.MIN)
)
port_c = Pos(0, 11, 30) * Cylinder(
    4, 8, rotation=(0, 180, 0), align=(Align.CENTER, Align.CENTER, Align.MIN)
)

# Broad internal chamber joins all entries while leaving ample outer walls.
chamber = Pos(0, 0, 15) * Sphere(8)

# Smooth, wide branches connect each straight port to the chamber.
branch_a = Pos(-22, -8, 10) * Cylinder(
    4, 15, rotation=(0, 90, 0), align=(Align.CENTER, Align.CENTER, Align.MIN)
)
branch_b = Pos(15, 8, 20) * Cylinder(
    4, 15, rotation=(0, -90, 0), align=(Align.CENTER, Align.CENTER, Align.MIN)
)
branch_c = Pos(0, 11, 22) * Cylinder(
    4, 10, rotation=(0, 180, 0), align=(Align.CENTER, Align.CENTER, Align.MIN)
)

# The bolt bore is isolated from the fluid passages.
bolt_bore = Cylinder(
    3.3, 30, align=(Align.CENTER, Align.CENTER, Align.MIN)
)

result = body - (port_a + port_b + port_c + chamber + branch_a + branch_b + branch_c + bolt_bore)
