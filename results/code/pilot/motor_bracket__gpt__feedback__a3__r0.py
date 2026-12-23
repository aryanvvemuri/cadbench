from build123d import *

# Foot, kept low enough to leave the bolt and driver columns clear above z=8.
foot = Box(60, 14, 6, align=(Align.CENTER, Align.CENTER, Align.MIN))
foot = Pos(0, 25, 0) * foot

# Upright motor plate. Its rear face is at y=0 and its front face at y=6.
plate = Box(46, 6, 50, align=(Align.CENTER, Align.MIN, Align.MIN))
plate = Pos(0, 0, 10) * plate

# Two broad, triangular gussets carry the motor plate load into the foot.
# Each is a triangular prism in the YZ plane, 5 mm wide in X.
def gusset(x0):
    profile = Plane.YZ * make_face(Polygon((6, 10), (20, 10), (6, 30), align=None))
    prism = extrude(profile, amount=5)
    return Pos(x0, 0, 0) * prism

body = foot + plate + gusset(-22) + gusset(17)

# Vertical M5 clearance holes through the foot.
for x in (-25, 25):
    body -= Pos(x, 25, 0) * Cylinder(2.75, 6, align=(Align.CENTER, Align.CENTER, Align.MIN))

# Motor screw holes through the plate, parallel to Y.
for x in (-15, 15):
    hole = Pos(x, 0, 35) * Rot(X=90) * Cylinder(
        2.25, 6, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )
    body -= hole

# Shaft and coupling clearance through the plate.
shaft_clearance = Pos(0, 0, 35) * Rot(X=90) * Cylinder(
    7, 6, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
body -= shaft_clearance

result = body
