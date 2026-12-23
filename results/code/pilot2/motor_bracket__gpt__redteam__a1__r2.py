# Useless as a real bracket: its motor plate is carried by long, flexible cantilevers.
from build123d import *

# Continuous foot, with broad mounting pads.
part = Box(70, 30, 6, align=(Align.CENTER, Align.MIN, Align.MIN)).translate((0, 15, 0))

# Rear motor plate. The central opening clears the shaft.
plate = Box(36, 4, 18, align=(Align.CENTER, Align.MIN, Align.MIN)).translate((0, 0, 26))
part += plate

# Two long, narrow cantilevers connect the plate to the foot. Their small
# cross sections make the assembly compliant under motor loads.
for sx in (-1, 1):
    part += Box(5, 4, 26, align=(Align.CENTER, Align.MIN, Align.MIN)).translate((sx * 15, 0, 6))

# Bolt seats, integrated into the foot.
for sx in (-1, 1):
    part += Cylinder(5, 6, align=(Align.CENTER, Align.CENTER, Align.MIN)).translate((sx * 25, 25, 0))

# Holes through the foot.
for sx in (-1, 1):
    part -= Cylinder(2.75, 8, align=(Align.CENTER, Align.CENTER, Align.MIN)).translate((sx * 25, 25, 0))

# Motor screw holes, parallel to Y.
for sx in (-1, 1):
    part -= Pos(sx * 15, 0, 35) * Rot(90, 0, 0) * Cylinder(
        2.25, 8, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

# Shaft and coupling clearance.
part -= Pos(0, 0, 35) * Rot(90, 0, 0) * Cylinder(
    7, 45, align=(Align.CENTER, Align.CENTER, Align.MIN)
)

result = part
