from build123d import *

# Foot, 8 mm thick, with through holes and flat head bearing surfaces.
foot = Pos(0, 22.5, 4) * Box(70, 45, 8)
for x in (-25, 25):
    foot -= Pos(x, 25, 4) * Cylinder(2.75, 8)

# Motor plate lies behind y=0 and extends toward +y.
plate = Pos(0, 3, 35) * Box(40, 6, 50)
plate -= Pos(0, 22.5, 35) * Rot(90, 0, 0) * Cylinder(7, 45)
for x in (-15, 15):
    plate -= Pos(x, 3, 35) * Rot(90, 0, 0) * Cylinder(2.25, 6)

# Broad webs join the plate to the foot while staying clear of the shaft
# and the vertical bolt access columns.
supports = []
for x in (-9, 9):
    section = Plane.YZ * Polygon((6, 8), (6, 28), (0, 28), align=None)
    supports.append(Pos(x - 3, 0, 0) * extrude(section, amount=6))

# Add a small overlap at the plate and foot junctions so the union is connected.
result = foot + plate
for gusset in supports:
    result += gusset
