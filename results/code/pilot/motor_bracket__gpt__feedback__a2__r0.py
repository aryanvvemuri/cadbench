from build123d import *

# Foot, with the two vertical bolt holes.
foot = Pos(0, 22.5, 4) * Box(70, 45, 8)
for x in (-25, 25):
    foot -= Pos(x, 25, 4) * Cylinder(2.75, 8)

# Motor plate on y=0. Its thickness extends toward +y.
plate = Pos(0, 3, 35) * Box(40, 6, 50)
# Clear the shaft and coupling path.
plate -= Pos(0, 22.5, 35) * Rot(90, 0, 0) * Cylinder(7, 45)
# Mounting screws, with clearance for heads and drivers from the +y side.
for x in (-15, 15):
    plate -= Pos(x, 3, 35) * Rot(90, 0, 0) * Cylinder(2.25, 6)

# Two broad, sloped gussets carry plate loads into the foot. Their x locations
# leave the bolt access columns clear.
supports = []
for x in (-9, 9):
    # A triangular section in the yz plane, 6 mm wide in x.
    section = Plane.YZ * Polygon((6, 8), (6, 28), (0, 28), align=None)
    gusset = Pos(x - 3, 0, 0) * extrude(section, amount=6)
    supports.append(gusset)

result = foot + plate
for gusset in supports:
    result += gusset
