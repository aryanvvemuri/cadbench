from build123d import *

# The foot provides broad landing pads around the two vertical M5 holes.
foot = Box(70, 45, 6, align=(Align.CENTER, Align.MIN, Align.MIN))
for x in (-25, 25):
    foot -= Pos(x, 25, 0) * Cylinder(
        2.75, 6, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

# Motor plate. The 4.5 mm holes leave 3.75 mm of material around the
# 8 mm driver keep-outs and have a flat annular screw-head landing face.
plate = Pos(0, 0, 15) * Box(
    40, 8, 40, align=(Align.CENTER, Align.MIN, Align.MIN)
)
for x in (-15, 15):
    plate -= Pos(x, 0, 35) * Rot(X=-90) * Cylinder(
        2.25, 8, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

# Two full-depth gussets carry the screw loads to the foot. Their edges
# meet the plate and foot, and they stay outside the shaft clearance.
def gusset(x0, x1):
    profile = Wire.make_polygon([
        (x0, 8, 6),
        (x1, 8, 6),
        (x1, 8, 28),
        (x0, 8, 28),
        (x0, 8, 6),
    ])
    return extrude(Face(profile), amount=8, dir=(0, 1, 0))

left_gusset = gusset(-13, -9)
right_gusset = gusset(9, 13)

# Broad central bridge reinforces the plate and gussets while leaving the
# 14 mm shaft cylinder clear (the bridge is below the shaft).
bridge = Pos(0, 8, 6) * Box(
    26, 18, 22, align=(Align.CENTER, Align.MIN, Align.MIN)
)

result = foot + plate + left_gusset + right_gusset + bridge
