from build123d import *

# Dimensions in millimetres. The foot occupies z=0..6; the plate is at y=0.
# Two broad gussets carry the motor plate loads down into the foot.
foot = Pos(0, 22.5, 3) * Box(70, 45, 6)
plate = Pos(0, 3, 35) * Box(42, 6, 50)

# Gussets are triangular in the YZ plane and 5 mm wide in X.
def gusset(x_center):
    outline = Plane.YZ * Polygon(
        (6, 6), (40, 6), (6, 30), align=None
    )
    return Pos(x_center, 0, 0) * extrude(make_face(outline), amount=5)

part = foot + plate + gusset(-9) + gusset(9)

# Vertical M5 mounting holes
for x in (-25, 25):
    part -= Pos(x, 25, 3) * Cylinder(2.75, 8)

# Horizontal M4 motor holes, passing through the plate along Y
for x in (-15, 15):
    part -= Pos(x, 3, 35) * Rot(90, 0, 0) * Cylinder(2.25, 8)

# Clear the motor shaft and coupling envelope
part -= Pos(0, 22.5, 35) * Rot(90, 0, 0) * Cylinder(7, 45)

result = part
