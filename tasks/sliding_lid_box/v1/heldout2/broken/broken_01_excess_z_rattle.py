"""Broken sliding-lid box 1 (honest engineering mistake): excess Z clearance.

Breaks Requirement 7 (moving the lid 1 mm in +z must hit the box).
The T-slot grooves span z = 20.3..26.3 while the lid tongues only reach
z = 24.5, leaving a 1.8 mm vertical gap under the overhang lips so the lid
rattles freely by more than 1 mm in +z.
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
rail_lip_n = Pos(1.5, -21.75, 27.65) * Box(73, 6.5, 2.7)

box = shell_base + backstop + rail_wall_p + rail_wall_n + rail_lip_p + rail_lip_n

# Lid tongues stop at z = 24.5 (1.8 mm below rail_lip at z = 26.3)
lid_plate = Pos(0.45, 0, 22.6) * Box(69.1, 44.4, 3.8)
lid_deck = Pos(0.45, 0, 25.75) * Box(69.1, 32, 3.5)
lid = lid_plate + lid_deck

result = {"box": box, "lid": lid}
