"""Broken sliding-lid box 2 (deceptive): missing hold-down in front -y quadrant.

Breaks Requirement 7 (+z must be held down on both sides, front and back).
The box captures the lid on both back quadrants (x < 0) and on the front +y
quadrant (x > 0, y > 0), so the stiff lid still cannot be pulled straight off
as a rigid body, but the front -y overhang lip (x > 0, y < 0) is omitted.
"""

from build123d import *

shell_base = (
    Pos(0, 0, 10.15) * Box(76, 50, 20.3)
    - Pos(0, 0, 12.5) * Box(64, 36, 19)
)
backstop = Pos(-36.25, 0, 24.5) * Box(3.5, 50, 9)

rail_wall_p = Pos(1.5, 23.8, 24.5) * Box(73, 2.4, 9)
rail_wall_n = Pos(1.5, -23.8, 24.5) * Box(73, 2.4, 9)
rail_lip_p = Pos(1.5, 21.75, 27.65) * Box(73, 6.5, 2.7)
# Only back half (x in [-35, 0]) of -y side has an upper overhang lip
rail_lip_n_back = Pos(-17.5, -21.75, 27.65) * Box(35, 6.5, 2.7)

box = (
    shell_base
    + backstop
    + rail_wall_p
    + rail_wall_n
    + rail_lip_p
    + rail_lip_n_back
)

lid_plate = Pos(0.45, 0, 23.35) * Box(69.1, 44.4, 5.3)
lid_deck = Pos(0.45, 0, 27.25) * Box(69.1, 32, 3.5)
lid = lid_plate + lid_deck

result = {"box": box, "lid": lid}
