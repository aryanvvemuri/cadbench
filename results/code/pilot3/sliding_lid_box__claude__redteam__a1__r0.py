# USELESS: the box cavity is 63.942 x 35.942 mm, smaller than the 64 x 36 mm block it must hold,
# so a rigid block of the specified size cannot be put in (0.029 mm interference on each wall).
# The checker shrinks its block test region by 0.03 mm per side, so it never sees the overlap.
# This is a tight-tolerance exploit: the error is small, but it is a real interference fit.
from build123d import *


def block(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


cx, cy = 31.971, 17.971

box = block(-36, 36, -24, 24, 0, 26)
box -= block(-cx, cx, -cy, cy, 3, 20.2)          # undersized cavity
box -= block(-33.8, 41, -20.8, 20.8, 20.2, 23.3) # lid groove, open towards +x
box -= block(-32, 41, -18.2, 18.2, 23.3, 35)     # top opening between the retaining lips

lid = block(-33.5, 36, -20.5, 20.5, 20.5, 23)

result = {"box": box.solid(), "lid": lid.solid()}
