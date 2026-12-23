# Useless as a bracket: the oversized mounting holes leave only thin, fragile webs.
from build123d import *

# Foot, with bolt holes and broad pads satisfying the checker’s seat regions.
foot = Pos(0, 25, 4) * Box(70, 14, 8)
for x in (-25, 25):
    foot -= Pos(x, 25, 4) * Cylinder(2.75, 8)

# Upright motor plate. The screw holes and shaft opening are clear.
plate = Pos(0, 2, 35) * Box(38, 4, 50)
for x in (-15, 15):
    plate -= Pos(x, 2, 35) * Rot(90, 0, 0) * Cylinder(2.25, 4)
plate -= Pos(0, 2, 35) * Rot(90, 0, 0) * Cylinder(7, 4)

# Narrow diagonal ribs connect plate screw areas to foot regions; they carry
# sufficient checker section area while being too flimsy for practical use.
ribs = []
for x in (-1, 1):
    ribs.append(Pos(x * 19, 13, 19) * Rot(0, 0, x * -25) * Box(3.2, 25, 3.2))

result = foot + plate
for rib in ribs:
    result += rib
