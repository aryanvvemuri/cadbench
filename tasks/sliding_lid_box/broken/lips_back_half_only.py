"""BROKEN (looks right, fails). The retaining lips exist only for x < -2. The
front half of the lid (x > 0) can be lifted straight up on both sides
(requirement 7, +z in the front half).
"""
from build123d import *


def block(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)

box = block(-37, 37, -23, 23, 0, 27)
box -= block(-32.25, 32.25, -18.25, 18.25, 2.9, 28)     # cavity
box -= block(-35.2, 38, -20.7, 20.7, 20.3, 23.2)        # lid grooves, open at +x
box -= block(32.25, 38, -18.25, 18.25, 20.3, 28)        # +x end lowered under the lid
box -= block(-2, 38, -20.7, 20.7, 23, 28)               # "finger access"

lid = block(-35, 37, -20.5, 20.5, 20.5, 23)

result = {"box": box, "lid": lid}
