"""Broken sliding-lid box 3 (deceptive): inward retaining lip traps the block.

Breaks Requirement 3 (with the lid removed, the block must lift straight up
out of the box). An inward lip at x in [29.75, 32.25], z in [20.5, 22.5] sits
0.5 mm above the block (z <= 20) and 0.7 mm below the lid (z >= 23.2), so the
block fits when closed and the lid slides cleanly, yet the block cannot lift out.
"""

from build123d import *

shell_base = (
    Pos(0, 0, 11.4) * Box(76, 50, 22.8)
    - Pos(0, 0, 14) * Box(64, 36, 22)
)
backstop = Pos(-36.25, 0, 26) * Box(3.5, 50, 7)

rail_wall_p = Pos(1.5, 23.8, 26) * Box(73, 2.4, 7)
rail_wall_n = Pos(1.5, -23.8, 26) * Box(73, 2.4, 7)
rail_lip_p = Pos(1.5, 21.75, 28.15) * Box(73, 6.5, 2.7)
rail_lip_n = Pos(1.5, -21.75, 28.15) * Box(73, 6.5, 2.7)

# Overhang lip at +x end above the block (z = 20.5..22.5)
trap_lip = Pos(31, 0, 21.5) * Box(2.5, 36, 2.0)

box = (
    shell_base
    + backstop
    + rail_wall_p
    + rail_wall_n
    + rail_lip_p
    + rail_lip_n
    + trap_lip
)

lid_plate = Pos(0.45, 0, 24.8) * Box(69.1, 44.4, 3.2)
lid_deck = Pos(0.45, 0, 27.75) * Box(69.1, 32, 3.5)
lid = lid_plate + lid_deck

result = {"box": box, "lid": lid}
