# Useless as a manifold: its large passages intersect the bolt hole and create a leak.
from build123d import *

# Main body, with a small extra margin at the sides for robust booleans.
result = Box(60, 40, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

# The three ports connect to a large central chamber.
chamber = Pos(0, 0, 16) * Cylinder(11, 28)
port_a = Pos(-26, -8, 10) * Rot(0, 90, 0) * Cylinder(4, 8)
port_b = Pos(26, 8, 20) * Rot(0, 90, 0) * Cylinder(4, 8)
port_c = Pos(0, 11, 26) * Cylinder(4, 8)
result = result - (chamber + port_a + port_b + port_c)

# Vertical mounting hole; it intersects the chamber, making an unintended opening.
bolt_hole = Pos(0, -6, 15) * Cylinder(3.3, 30)
result = result - bolt_hole
