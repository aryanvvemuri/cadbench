from build123d import *

# Base foot: the bolt holes have 3 mm of material around them.
foot = Pos(0, 25, 0) * Box(
    60, 14, 6, align=(Align.CENTER, Align.CENTER, Align.MIN)
)

# Motor plate, with its rear face on y=0.
plate = Pos(0, 0, 10) * Box(
    46, 6, 50, align=(Align.CENTER, Align.MIN, Align.MIN)
)

body = foot + plate

# Two connected gussets. Their sloping faces provide a load path from the
# plate down to the foot, and their inner edges leave the shaft passage clear.
for x0 in (-20, 15):
    profile = Plane.YZ * make_face(
        Polygon((6, 10), (20, 10), (6, 30), align=None)
    )
    body += Pos(x0, 0, 0) * extrude(profile, amount=5)

# Join the foot and gussets with low connecting webs. These sit below the
# bolt access columns and make the bracket a single continuous solid.
for x in (-17.5, 17.5):
    body += Pos(x, 10, 6) * Box(
        5, 8, 4, align=(Align.CENTER, Align.MIN, Align.MIN)
    )

# Vertical M5 clearance holes through the foot.
for x in (-25, 25):
    body -= Pos(x, 25, 0) * Cylinder(
        2.75, 6, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

# M4 motor screw holes, parallel to Y.
for x in (-15, 15):
    body -= Pos(x, 0, 35) * Rot(X=-90) * Cylinder(
        2.25, 6, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

# Shaft and coupling clearance through the motor plate.
body -= Pos(0, 0, 35) * Rot(X=-90) * Cylinder(
    7, 6, align=(Align.CENTER, Align.CENTER, Align.MIN)
)

result = body
