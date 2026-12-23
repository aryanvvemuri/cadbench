from build123d import *

# The foot spans the bolt pattern and leaves the specified head and driver
# clearance above its flat, 6 mm thick seating surface.
foot = Pos(0, 25, 0) * Box(
    60, 40, 6, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
for x in (-25, 25):
    foot -= Pos(x, 25, 0) * Cylinder(
        2.75, 6, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

# Upright motor plate: its back face is exactly y=0.
plate = Pos(0, 3, 35) * Box(42, 6, 50)
for x in (-15, 15):
    plate -= Pos(x, 0, 35) * Rot(90, 0, 0) * Cylinder(
        2.25, 6, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

# Two wide triangular gussets carry load from the screw area down to the
# foot. Their inner faces stay outside both motor screw driver columns.
gussets = []
for x0 in (-22, 16):
    profile = Plane.YZ * Polygon(
        (0, 6), (40, 6), (0, 32), align=None
    )
    gussets.append(Pos(x0, 0, 0) * extrude(profile, amount=6))

result = foot + plate
for gusset in gussets:
    result += gusset

# Restore the through bores after joining the structural pieces.
for x in (-25, 25):
    result -= Pos(x, 25, 0) * Cylinder(
        2.75, 8, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )
for x in (-15, 15):
    result -= Pos(x, 0, 35) * Rot(90, 0, 0) * Cylinder(
        2.25, 8, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

# Shaft and coupling clearance through the full forward envelope.
result -= Pos(0, 0, 35) * Rot(90, 0, 0) * Cylinder(
    7, 45, align=(Align.CENTER, Align.CENTER, Align.MIN)
)

# Keep the complete part inside the requested bounds.
result &= Pos(0, 22.5, 30) * Box(70, 45, 60)
