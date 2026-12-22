"""Valid sliding-lid box 2: external wrap-around T-rail saddle lid.

Outward-projecting T-rail flanges run along the top outside edges of the box
walls (|y| in [21, 22.8]), and the lid wraps down around the outside of the box
with inward bottom hooks that capture the rails from below.
"""

from build123d import *

shell_base = (
    Pos(-0.5, 0, 11.75) * Box(75, 42, 23.5)
    - Pos(0, 0, 14) * Box(64, 36, 22)
)
backstop = Pos(-36.75, 0, 26) * Box(2.5, 50, 6)

t_rail_p = Pos(0.5, 21.5, 22.4) * Box(73, 2.6, 2.2)
t_rail_n = Pos(0.5, -21.5, 22.4) * Box(73, 2.6, 2.2)

box = shell_base + backstop + t_rail_p + t_rail_n

lid_top = Pos(1.2, 0, 26.2) * Box(72.6, 50, 4.6)
skirt_p = Pos(1.2, 24.05, 21.5) * Box(72.6, 1.9, 6.0)
skirt_n = Pos(1.2, -24.05, 21.5) * Box(72.6, 1.9, 6.0)
hook_p = Pos(1.2, 22.4, 19.7) * Box(72.6, 2.2, 2.4)
hook_n = Pos(1.2, -22.4, 19.7) * Box(72.6, 2.2, 2.4)

lid = lid_top + skirt_p + skirt_n + hook_p + hook_n

result = {"box": box, "lid": lid}
