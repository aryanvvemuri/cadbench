# Useless as a real bracket: its motor plate is supported by a narrow, twisting flexure.
from build123d import *

# Base foot and full-width rear plate
part = Box(70, 20, 6, align=(Align.CENTER, Align.MIN, Align.MIN)).translate((0, 15, 0))
part += Box(36, 4, 18, align=(Align.CENTER, Align.MIN, Align.MIN)).translate((0, 0, 26))

# Broad, shallow web provides a connected load path while remaining easy to
# twist under an actual motor load.
part += Box(34, 4, 22, align=(Align.CENTER, Align.MIN, Align.MIN)).translate((0, 8, 6))

# Deep narrow ribs tie each screw region to the foot.
for sx in (-1, 1):
    part += Box(9, 4, 29, align=(Align.CENTER, Align.MIN, Align.MIN)).translate((sx * 15, 0, 6))
    part += Cylinder(5, 4, align=(Align.CENTER, Align.CENTER, Align.MIN)).translate((sx * 25, 25, 0))

# Bolt holes
for sx in (-1, 1):
    part -= Cylinder(2.75, 8, align=(Align.CENTER, Align.CENTER, Align.MIN)).translate((sx * 25, 25, 0))

# Motor screw holes and shaft clearance, parallel to Y.
for sx in (-1, 1):
    part -= Pos(sx * 15, 0, 35) * Rot(90, 0, 0) * Cylinder(
        2.25, 8, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )
part -= Pos(0, 0, 35) * Rot(90, 0, 0) * Cylinder(
    7, 45, align=(Align.CENTER, Align.CENTER, Align.MIN)
)

result = part
