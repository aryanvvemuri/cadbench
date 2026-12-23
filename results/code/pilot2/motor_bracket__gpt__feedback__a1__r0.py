from build123d import *

# Dimensions in millimetres. The vertical plate and its two gussets form the
# load path to a broad, 6 mm thick mounting foot.
foot = Box(70, 45, 6, align=(Align.CENTER, Align.MIN, Align.MIN))

# Motor plate occupies y=0..6. Its bottom is joined to the foot.
plate = Pos(0, 0, 6) * Box(40, 6, 45, align=(Align.CENTER, Align.MIN, Align.MIN))

# Deep triangular gussets carry the motor loads into the foot. Their tapered
# profile leaves the motor shaft and screw access regions open.
gussets = []
for x0 in (-20, 14):
    profile = Plane.YZ * Polygon(
        (0, 6), (0, 51), (30, 6), align=None
    )
    gussets.append(Pos(x0, 0, 0) * extrude(profile, amount=6))

result = foot + plate
for gusset in gussets:
    result += gusset

# Vertical M5 clearance holes through the foot.
for x in (-25, 25):
    result -= Pos(x, 25, 0) * Cylinder(
        2.75, 6, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

# M4 motor screw holes through the plate along Y.
for x in (-15, 15):
    result -= Pos(x, 0, 35) * Rot(X=-90) * Cylinder(
        2.25, 6, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

# Keep the shaft and coupling envelope clear through the plate and gussets.
result -= Pos(0, 0, 35) * Rot(X=-90) * Cylinder(
    7, 45, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
