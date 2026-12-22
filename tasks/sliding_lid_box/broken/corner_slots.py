"""BROKEN (looks right, fails). The cavity is 4 mm roomier than the block all
round and the four vertical corners of the box are cut away below the lid. Each
slot is about 5.4 mm across: nothing shows looking straight out from the block,
but a 3 mm ball can get out (requirement 11).
"""
from build123d import *


def block(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)

box = block(-39, 39, -25, 25, 0, 27)
box -= block(-36, 36, -22, 22, 2.9, 28)                 # oversize cavity
box -= block(-37.2, 40, -23.2, 23.2, 20.3, 23.2)        # lid grooves, open at +x
box -= block(36, 40, -22, 22, 20.3, 28)                 # +x end lowered under the lid
for sx in (-1, 1):
    for sy in (-1, 1):                                  # corner slots
        box -= block(*sorted((sx * 32.2, sx * 40)), *sorted((sy * 18.2, sy * 26)), 2.9, 20.3)

lid = block(-37, 39, -23, 23, 20.5, 23)

result = {"box": box, "lid": lid}
