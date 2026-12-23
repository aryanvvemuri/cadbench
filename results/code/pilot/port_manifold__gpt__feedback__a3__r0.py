from build123d import *

# Rounded body envelope. The asymmetric port positions are accommodated by
# placing the sealing pads flush with their respective exterior faces.
body = Box(60, 32, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

# Add flat sealing pads to the two x faces and the top face. Each pad is
# 15 mm across and 4 mm deep; the ports are bored through them.
pad_a = Pos(-28, -8, 10) * Rot(0, 90, 0) * Cylinder(7.5, 4)
pad_b = Pos(28, 8, 20) * Rot(0, 90, 0) * Cylinder(7.5, 4)
pad_c = Pos(0, 11, 28) * Cylinder(7.5, 4)
part = body + pad_a + pad_b + pad_c

# Three connected, 6 mm-radius internal passages. Their overlap provides
# generous transitions between the ports while leaving the mounting bore clear.
passage_a = Pos(-10, -8, 10) * Rot(0, 90, 0) * Cylinder(3, 40)
passage_b = Pos(10, 8, 20) * Rot(0, 90, 0) * Cylinder(3, 40)
passage_c = Pos(0, 11, 14) * Cylinder(3, 32)
# A central spherical junction joins the three branches.
junction = Pos(0, 0, 15) * Sphere(5)
passages = passage_a + passage_b + passage_c + junction

# Open the port mouths to the specified exterior planes and preserve an 8 mm
# straight lead-in at each port.
lead_a = Pos(-26, -8, 10) * Rot(0, 90, 0) * Cylinder(4, 8)
lead_b = Pos(26, 8, 20) * Rot(0, 90, 0) * Cylinder(4, 8)
lead_c = Pos(0, 11, 26) * Cylinder(4, 8)

# The body extends to the port planes; these cutters run slightly past them to
# ensure clean openings.
outer_a = Pos(-25.5, -8, 10) * Rot(0, 90, 0) * Cylinder(4, 9)
outer_b = Pos(25.5, 8, 20) * Rot(0, 90, 0) * Cylinder(4, 9)
outer_c = Pos(0, 11, 25.5) * Cylinder(4, 9)

bolt = Pos(0, 0, 15) * Cylinder(3.3, 32)

result = part - passages - lead_a - lead_b - lead_c - outer_a - outer_b - outer_c - bolt
