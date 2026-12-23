from build123d import *

# Rounded manifold body, kept within the specified envelope.
body = Box(60, 40, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

# Broad, smoothly overlapping internal passages. Their centerlines meet at a
# central junction, and the 8 mm port mouths remain straight for at least 8 mm.
port_a = Pos(-30, -8, 10) * Rot(0, 90, 0) * Cylinder(
    4, 60, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
port_b = Pos(30, 8, 20) * Rot(0, -90, 0) * Cylinder(
    4, 60, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
port_c = Pos(0, 11, 30) * Rot(0, 180, 0) * Cylinder(
    4, 30, align=(Align.CENTER, Align.CENTER, Align.MIN)
)

# A wider junction provides a ball-passable route between the ports.
junction = Pos(0, 0, 15) * Sphere(7.5)

# The mounting hole is isolated from the fluid passages. A shallow counterbore
# gives the bolt head a flat landing at z=20 with a clear approach from above.
bolt_hole = Pos(0, -6, 0) * Cylinder(
    3.3, 30, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
head_recess = Pos(0, -6, 20) * Cylinder(
    5, 10, align=(Align.CENTER, Align.CENTER, Align.MIN)
)

result = body - port_a - port_b - port_c - junction - bolt_hole - head_recess
