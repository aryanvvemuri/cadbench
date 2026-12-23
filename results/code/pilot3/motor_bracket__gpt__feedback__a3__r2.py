from build123d import *

# Six millimetre base, with broad bearing pads around both bolt holes.
foot = Pos(0, 25, 0) * Box(
    60, 40, 6, align=(Align.CENTER, Align.CENTER, Align.MIN)
)

# The plate occupies y=0..6. Its motor bores pass through the full thickness.
plate = Pos(0, 3, 35) * Box(42, 6, 50)
for x in (-15, 15):
    plate -= Pos(x, 0, 35) * Rot(-90, 0, 0) * Cylinder(
        2.25, 6, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

# Gussets carry load from below the screw region to the foot. Their x ranges
# remain outside the screw driver columns and the shaft/coupling clearance.
gussets = []
for x0 in (-23, 17):
    profile = Plane.YZ * Polygon((0, 6), (40, 6), (0, 32), align=None)
    gussets.append(Pos(x0, 0, 0) * extrude(profile, amount=6))

result = foot + plate
for gusset in gussets:
    result += gusset

# Through holes in the foot.
for x in (-25, 25):
    result -= Pos(x, 25, 0) * Cylinder(
        2.75, 6, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

# Re-cut motor bores after joining the gussets and plate.
for x in (-15, 15):
    result -= Pos(x, 0, 35) * Rot(-90, 0, 0) * Cylinder(
        2.25, 6, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

# Open driver access above each bolt seat.
for x in (-25, 25):
    result -= Pos(x, 25, 8) * Cylinder(
        5.5, 52, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

# Motor screw driver access from the front face to the envelope limit.
for x in (-15, 15):
    result -= Pos(x, 8, 35) * Rot(-90, 0, 0) * Cylinder(
        4, 37, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

# Shaft and coupling clearance along +Y.
result -= Pos(0, 0, 35) * Rot(-90, 0, 0) * Cylinder(
    7, 45, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
