from build123d import *

# Base foot: 6 mm thick, with broad flat bolt seats.
body = Pos(0, 22.5, 3) * Box(70, 45, 6)

# Motor plate is behind the y=0 back face and extends toward +y.
# Its 6 mm thickness gives each screw a flat seat at y=6.
plate = Pos(0, 3, 35) * Box(40, 6, 50)
body = body + plate

# Broad, tapered side supports connect the plate to the foot. They sit
# outside the motor clearance and the bolt access columns.
for x_center in (-20, 20):
    section = Plane.YZ * Polygon(
        (6, 6), (42, 6), (6, 30), align=None
    )
    web = Pos(x_center - 4, 0, 0) * extrude(section, amount=8)
    body = body + web

# Vertical M5 clearance holes through the foot.
for x in (-25, 25):
    hole = Pos(x, 25, 0) * Cylinder(
        2.75, 6, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )
    body = body - hole

# M4 clearance holes through the motor plate, parallel to Y.
for x in (-15, 15):
    hole = Pos(x, -1, 35) * Rot(X=-90) * Cylinder(
        2.25, 8, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )
    body = body - hole

# Shaft and coupling clearance, open through the full bracket depth.
shaft_clearance = Pos(0, 0, 35) * Rot(X=-90) * Cylinder(
    7, 45, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
body = body - shaft_clearance

result = body
