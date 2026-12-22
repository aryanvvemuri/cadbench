"""Valid sliding-lid box 1: internal T-slot rail box with flush stepped lid.

The box captures the lid's side tongues inside T-slot channels outside the
block cavity (|y| >= 18.5) along the full length, with a flush upper deck on
the lid and 0.3 to 0.4 mm running clearances in every direction.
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

lid_plate = Pos(0.45, 0, 23.35) * Box(69.1, 44.4, 5.3)
lid_deck = Pos(0.45, 0, 27.25) * Box(69.1, 32, 3.5)
lid = lid_plate + lid_deck

result = {"box": box, "lid": lid}
