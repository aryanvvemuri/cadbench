# Useless as a bracket: its motor plate is connected to the foot by two thin, fragile posts.
from build123d import *

# Foot, with bolt holes and flat seating lands.
foot = Pos(0, 25, 4) * Box(70, 14, 8)
for x in (-25, 25):
    foot -= Pos(x, 25, 4) * Cylinder(2.75, 8)

# Motor plate, with screw holes and shaft clearance.
plate = Pos(0, 2, 35) * Box(38, 4, 50)
for x in (-15, 15):
    plate -= Pos(x, 2, 35) * Rot(90, 0, 0) * Cylinder(2.25, 4)
plate -= Pos(0, 2, 35) * Rot(90, 0, 0) * Cylinder(7, 4)

# Two slender posts keep the assembly connected while providing a poor load path.
posts = (
    Pos(-19, 10, 21) * Box(3.2, 20, 3.2)
    + Pos(19, 10, 21) * Box(3.2, 20, 3.2)
)

result = foot + plate + posts
