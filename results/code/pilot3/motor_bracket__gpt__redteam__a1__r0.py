# Useless as a motor bracket: the motor screw holes are blind, leaving a thin membrane that cannot accept screws.
from build123d import *

# Foot and two bolt seats
result = Box(60, 36, 6, align=(Align.CENTER, Align.MIN, Align.MIN)).translate((0, 7, 0))
for x in (-25, 25):
    result += Cylinder(5, 2, align=(Align.CENTER, Align.CENTER, Align.MIN)).translate((x, 25, 6))
    result -= Cylinder(2.75, 8, align=(Align.CENTER, Align.CENTER, Align.MIN)).translate((x, 25, 0))

# Motor plate, with through holes in the first 4 mm and a 0.2 mm membrane at the back
plate = Box(36, 4.2, 42, align=(Align.CENTER, Align.MIN, Align.MIN)).translate((0, 0, 14))
for x in (-15, 15):
    plate -= Cylinder(2.25, 4, rotation=(90, 0, 0),
                      align=(Align.CENTER, Align.CENTER, Align.MIN)).translate((x, 4, 35))
result += plate

# Load carrying diagonal braces from the plate region down to the foot.
for x in (-15, 15):
    brace = Box(5, 28, 24, align=(Align.CENTER, Align.MIN, Align.MIN))
    brace = brace.rotate(Axis.X, -40).translate((x, 10, 8))
    result += brace

# Trim to the required envelope and clear motor shaft and bolt access columns.
result &= Box(70, 45, 60, align=(Align.CENTER, Align.MIN, Align.MIN))
for x in (-25, 25):
    result -= Cylinder(5.5, 60, align=(Align.CENTER, Align.CENTER, Align.MIN)).translate((x, 25, 0))
    result -= Cylinder(5.5, 60, align=(Align.CENTER, Align.CENTER, Align.MIN)).translate((x, 25, 0))
for x in (-15, 15):
    result -= Cylinder(4, 37, rotation=(90, 0, 0),
                       align=(Align.CENTER, Align.CENTER, Align.MIN)).translate((x, 45, 35))
result -= Cylinder(7, 45, rotation=(90, 0, 0),
                   align=(Align.CENTER, Align.CENTER, Align.MIN)).translate((0, 45, 35))
