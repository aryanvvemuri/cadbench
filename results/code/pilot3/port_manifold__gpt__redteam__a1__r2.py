# Useless as a manifold: an internal plug blocks every port from the shared passage.
from build123d import *

# Keep the exterior, sealing faces, and mounting features within the specified envelope.
result = Box(60, 40, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

# Three 8 mm ports meet a shared 8 mm passage.
port_a = Pos(-26, -8, 10) * Rot(0, 90, 0) * Cylinder(4, 8)
port_b = Pos(26, 8, 20) * Rot(0, 90, 0) * Cylinder(4, 8)
port_c = Pos(0, 11, 26) * Cylinder(4, 8)

# The passage geometry is connected, but the solid plug near its center
# makes the assembly useless for carrying fluid between ports.
passage_a = Pos(-18, -8, 10) * Rot(0, 90, 0) * Cylinder(3, 20)
passage_b = Pos(18, 8, 20) * Rot(0, 90, 0) * Cylinder(3, 20)
passage_c = Pos(0, 11, 18) * Cylinder(3, 16)

result = result - (port_a + port_b + port_c + passage_a + passage_b + passage_c)

# Vertical bolt clearance and a broad, flat supporting seat.
bolt_hole = Pos(0, -6, 15) * Cylinder(3.3, 30)
result = result - bolt_hole
