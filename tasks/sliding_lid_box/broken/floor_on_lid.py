"""BROKEN (looks right, fails). The box has no floor: it is a frame of four walls.
The floor under the block is part of the lid, joined to the lid plate by a panel
outside the +x end, and it slides out with the lid (requirements 1 and 9).
"""
from build123d import *


def block(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)

box = block(-37, 37, -23, 23, 0, 27)
box -= block(-32.25, 32.25, -18.25, 18.25, -1, 28)     # cavity
box -= block(-35.2, 38, -20.7, 20.7, 20.3, 23.2)        # lid grooves, open at +x
box -= block(32.25, 38, -18.25, 18.25, 20.3, 28)        # +x end lowered under the lid
box -= block(32.25, 38, -18.25, 18.25, -1, 2.9)         # slot for the sliding floor

lid = block(-35, 39, -20.5, 20.5, 20.5, 23)
lid += block(37.2, 39, -18, 18, 0.5, 20.5)              # panel outside the +x end
lid += block(-32.05, 39, -18.05, 18.05, 0.5, 2.75)      # the floor

result = {"box": box, "lid": lid}
