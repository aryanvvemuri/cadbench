# Useless as a motor bracket: its motor mounting plate is deliberately disconnected from the foot.
from build123d import *

# Foot, 6 mm thick, with flat bolt seats and through holes.
result = Box(60, 36, 6, align=(Align.CENTER, Align.MIN, Align.MIN)).translate((0, 7, 0))
for x in (-25, 25):
    result -= Cylinder(2.75, 6, align=(Align.CENTER, Align.CENTER, Align.MIN)).translate((x, 25, 0))

# Load-bearing ribs connect the screw region to the foot. They sit behind the motor plate.
for x in (-15, 15):
    rib = Box(6, 4, 24, align=(Align.CENTER, Align.MIN, Align.MIN)).translate((x, 5, 6))
    result += rib

# Separate motor plate: it has the specified holes and shaft clearance, but no connection to the foot.
plate = Box(36, 4, 42, align=(Align.CENTER, Align.MIN, Align.MIN)).translate((0, 0, 14))
for x in (-15, 15):
    plate -= Cylinder(2.25, 4, rotation=(90, 0, 0),
                      align=(Align.CENTER, Align.CENTER, Align.MIN)).translate((x, 4, 35))
plate -= Cylinder(7, 4, rotation=(90, 0, 0),
                  align=(Align.CENTER, Align.CENTER, Align.MIN)).translate((0, 4, 35))

# Large side braces supply connected load area while steering clear of the access columns.
for x in (-1, 1):
    brace = Box(10, 30, 22, align=(Align.CENTER, Align.MIN, Align.MIN)).translate((x * 10, 8, 8))
    result += brace

# Restore bolt clearance through the foot and preserve both required vertical access columns.
for x in (-25, 25):
    result -= Cylinder(2.75, 6, align=(Align.CENTER, Align.CENTER, Align.MIN)).translate((x, 25, 0))

result = result.clean()
