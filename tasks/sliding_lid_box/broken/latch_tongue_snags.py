"""BROKEN (honest mistake). Two locating tongues hang from the underside of the
lid, just outside the block space, into pockets by the -x end wall. They fit
when closed, but after 0.2 mm of travel towards +x they run into the ends of
the pockets, so the lid cannot slide off (requirement 5).
"""
from build123d import *


def block(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)

box = block(-39, 37, -23, 23, 0, 27)
box -= block(-32.25, 32.25, -18.25, 18.25, 2.9, 28)     # cavity
box -= block(-37.2, 38, -20.7, 20.7, 20.3, 23.2)        # lid grooves, open at +x
box -= block(32.25, 38, -18.25, 18.25, 20.3, 28)        # +x end lowered under the lid

lid = block(-37, 37, -20.5, 20.5, 20.5, 23)
for s in (-1, 1):
    box -= block(-36.4, -34, *sorted((s * 18.2, s * 20.6)), 17.8, 20.5)   # pocket
    lid += block(-36.2, -34.2, *sorted((s * 18.4, s * 20.4)), 18, 20.5)   # tongue

result = {"box": box, "lid": lid}
