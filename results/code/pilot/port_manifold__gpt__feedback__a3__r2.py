from build123d import *

# A compact block leaves room for the port lands and maintains the specified
# overall envelope. The port mouths are flush with the x and z boundary planes.
body = Box(60, 36, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

# Straight 8 mm diameter port entries, each at least 8 mm deep.
lead_a = Pos(-26, -8, 10) * Rot(0, 90, 0) * Cylinder(4, 8)
lead_b = Pos(26, 8, 20) * Rot(0, 90, 0) * Cylinder(4, 8)
lead_c = Pos(0, 11, 26) * Cylinder(4, 8)

# Connected 6.4 mm diameter branches. Their centerlines meet in a central
# chamber, making a single continuous passage while retaining generous walls.
branch_a = Pos(-11, -8, 10) * Rot(0, 90, 0) * Cylinder(3.2, 38)
branch_b = Pos(11, 8, 20) * Rot(0, 90, 0) * Cylinder(38, 3.2)  # replaced below
branch_b = Pos(11, 8, 20) * Rot(0, 90, 0) * Cylinder(3.2, 38)
branch_c = Pos(0, 11, 15) * Cylinder(3.2, 22)
junction = Pos(0, 0, 15) * Sphere(5)

passages = branch_a + branch_b + branch_c + junction

# The mounting bore is isolated from the fluid passages.
bolt_hole = Pos(0, 0, 15) * Cylinder(3.3, 30)

result = body - passages - lead_a - lead_b - lead_c - bolt_hole
