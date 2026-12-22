"""Broken sliding-lid box 4 (deceptive): open -x end allows lid to slide both ways.

Breaks Requirement 7 (moving the lid 1 mm in -x must hit the box).
The -x wall stops at z = 20.3, which still fully encloses the block (z = 3..20),
and all four quadrants capture the lid in +/-y and +/-z, but there is no -x
backstop above z = 20.3 so the lid slides freely out through the -x end.
"""

from build123d import *

shell_base = (
    Pos(0, 0, 10.15) * Box(76, 50, 20.3)
    - Pos(0, 0, 12.5) * Box(64, 36, 19)
)

# Side rails extend full length without any -x backstop above z = 20.3
rail_wall_p = Pos(0, 23.8, 24.5) * Box(76, 2.4, 9)
rail_wall_n = Pos(0, -23.8, 24.5) * Box(76, 2.4, 9)
rail_lip_p = Pos(0, 21.75, 27.65) * Box(76, 6.5, 2.7)
rail_lip_n = Pos(0, -21.75, 27.65) * Box(76, 6.5, 2.7)

box = shell_base + rail_wall_p + rail_wall_n + rail_lip_p + rail_lip_n

lid_plate = Pos(0.45, 0, 23.35) * Box(69.1, 44.4, 5.3)
lid_deck = Pos(0.45, 0, 27.25) * Box(69.1, 32, 3.5)
lid = lid_plate + lid_deck

result = {"box": box, "lid": lid}
