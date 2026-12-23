# Useless as a bracket: the motor plate and foot are joined only by a brittle, narrow stem.
from build123d import *

# Foot with bolt holes and flat head seats.
foot = Pos(0, 25, 4) * Box(70, 14, 8)
for x in (-25, 25):
    foot -= Pos(x, 25, 4) * Cylinder(2.75, 8)

# Motor plate with screw holes and shaft clearance.
plate = Pos(0, 2, 35) * Box(38, 4, 50)
for x in (-15, 15):
    plate -= Pos(x, 2, 35) * Rot(90, 0, 0) * Cylinder(2.25, 4)
plate -= Pos(0, 2, 35) * Rot(90, 0, 0) * Cylinder(7, 4)

# A single thin central stem makes the piece connected but mechanically useless.
stem = Pos(0, 12, 21) * Box(3.2, 20, 3.2)

result = foot + plate + stem
