"""BROKEN (honest mistake). A locating tongue hangs from the underside of the
lid into a pocket in the -x end wall. It fits when closed, but after 0.2 mm of
travel towards +x it runs into the side of the pocket, so the lid cannot slide
off (requirement 5).
"""
from build123d import *


def block(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)

box = block(-39, 37, -23, 23, 0, 27)
box -= block(-32.25, 32.25, -18.25, 18.25, 2.9, 28)     # cavity
box -= block(-37.2, 38, -20.7, 20.7, 20.3, 23.2)        # lid grooves, open at +x
box -= block(32.25, 38, -18.25, 18.25, 20.3, 28)        # +x end lowered under the lid

box -= block(-36.4, -34, -8.2, 8.2, 17.8, 20.5)       # pocket for the tongue

lid = block(-37, 37, -20.5, 20.5, 20.5, 23)
lid += block(-36.2, -34.2, -8, 8, 18, 20.5)               # locating tongue

result = {"box": box, "lid": lid}
