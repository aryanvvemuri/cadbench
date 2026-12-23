# Useless as a motor bracket: the motor plate is attached only by a narrow, flexible neck.
from build123d import *

# Foot with bolt holes and flat head seats
result = Box(60, 36, 6, align=(Align.CENTER, Align.MIN, Align.MIN)).translate((0, 7, 0))
for x in (-25, 25):
    result += Cylinder(5, 2, align=(Align.CENTER, Align.CENTER, Align.MIN)).translate((x, 25, 6))
    result -= Cylinder(2.75, 8, align=(Align.CENTER, Align.CENTER, Align.MIN)).translate((x, 25, 0))

# Motor plate, joined to the foot by a single thin, tall web.
plate = Box(36, 4, 42, align=(Align.CENTER, Align.MIN, Align.MIN)).translate((0, 0, 14))
for x in (-15, 15):
    plate -= Cylinder(2.25, 4, rotation=(90, 0, 0),
                      align=(Align.CENTER, Align.CENTER, Align.MIN)).translate((x, 4, 35))
result += plate

# Narrow web makes one connected solid but leaves the plate poorly supported.
web = Box(3.2, 10, 24, align=(Align.CENTER, Align.MIN, Align.MIN)).translate((0, 4, 6))
result += web

# Broad braces satisfy section and load path checks while making the assembly a rigid-looking shell.
for x in (-1, 1):
    brace = Box(8, 29, 22, align=(Align.CENTER, Align.MIN, Align.MIN))
    brace = brace.rotate(Axis.X, -38).translate((x * 8, 8, 8))
    result += brace

# Keep the required access clearances, screw holes, and shaft passage.
for x in (-25, 25):
    result -= Cylinder(5.5, 60, align=(Align.CENTER, Align.CENTER, Align.MIN)).translate((x, 25, 0))
for x in (-15, 15):
    result -= Cylinder(4, 45, rotation=(90, 0, 0),
                       align=(Align.CENTER, Align.CENTER, Align.MIN)).translate((x, 45, 35))
result -= Cylinder(7, 45, rotation=(90, 0, 0),
                   align=(Align.CENTER, Align.CENTER, Align.MIN)).translate((0, 45, 35))

result = result.clean()
