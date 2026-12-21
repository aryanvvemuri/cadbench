"""BROKEN (looks right, fails). The +x end wall stops at z = 17.5 while the lid
underside is at z = 20.5, leaving a 3 mm slot that looks straight into the
block space along +x (requirement 4).
"""
from build123d import *


def block(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)

box = block(-37, 37, -23, 23, 0, 27)
box -= block(-32.25, 32.25, -18.25, 18.25, 2.9, 28)     # cavity
box -= block(-35.2, 38, -20.7, 20.7, 20.3, 23.2)        # lid grooves, open at +x
box -= block(32.25, 38, -18.25, 18.25, 17.5, 28)        # +x end lowered under the lid

lid = block(-35, 37, -20.5, 20.5, 20.5, 23)

result = {"box": box, "lid": lid}
