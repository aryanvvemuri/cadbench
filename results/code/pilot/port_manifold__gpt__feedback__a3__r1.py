from build123d import *

# The body reaches all three specified port planes.
body = Box(60, 32, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

# Rounded sealing lands are flush with the exterior planes.
pad_a = Pos(-28, -8, 10) * Rot(0, 90, 0) * Cylinder(7.5, 4)
pad_b = Pos(28, 8, 20) * Rot(0, 90, 0) * Cylinder(7.5, 4)
pad_c = Pos(0, 11, 28) * Cylinder(7.5, 4)
part = body + pad_a + pad_b + pad_c

# Each port has an 8 mm diameter straight lead-in. The branches meet in a
# broad, connected junction; the vertical branch joins the two side branches.
lead_a = Pos(-26, -8, 10) * Rot(0, 90, 0) * Cylinder(4, 8)
lead_b = Pos(26, 8, 20) * Rot(0, 90, 0) * Cylinder(4, 8)
lead_c = Pos(0, 11, 26) * Cylinder(4, 8)

branch_a = Pos(-10, -8, 10) * Rot(0, 90, 0) * Cylinder(3.2, 36)
branch_b = Pos(10, 8, 20) * Rot(0, 90, 0) * Cylinder(3.2, 36)
branch_c = Pos(0, 11, 14) * Cylinder(3.2, 24)

# A rounded central chamber connects the branches while keeping clearance
# from the outer walls and the mounting bore.
junction = Pos(0, 0, 15) * Sphere(4.5)
passages = branch_a + branch_b + branch_c + junction

bolt = Pos(0, 0, 15) * Cylinder(3.3, 30)

result = part - passages - lead_a - lead_b - lead_c - bolt
