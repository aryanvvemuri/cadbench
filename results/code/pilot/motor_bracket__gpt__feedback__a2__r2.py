from build123d import *

# Foot: 70 x 45 mm, with through holes and flat bolt bearing surfaces.
foot = Pos(0, 22.5, 4) * Box(70, 45, 8)
for x in (-25, 25):
    foot -= Pos(x, 25, 4) * Cylinder(2.75, 8)

# Motor plate at the rear edge of the foot. Its back face is y = 0.
plate = Pos(0, 3, 35) * Box(40, 6, 50)

# Shaft clearance and motor screw holes run parallel to Y.
plate -= Pos(0, 22.5, 35) * Rot(90, 0, 0) * Cylinder(7, 45)
for x in (-15, 15):
    plate -= Pos(x, 3, 35) * Rot(90, 0, 0) * Cylinder(2.25, 6)

# Triangular gussets overlap both plate and foot, making one connected solid.
supports = []
for x in (-9, 9):
    section = Plane.YZ * Polygon((0, 8), (6, 8), (6, 28), (0, 28), align=None)
    supports.append(Pos(x - 3, 0, 0) * extrude(section, amount=6))

result = foot + plate
for gusset in supports:
    result += gusset
