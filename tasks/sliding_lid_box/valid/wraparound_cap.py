"""VALID. Inverted arrangement: the box has external flanges and the lid wraps
outside them with C-shaped hooks; a downturned tab at the +x end of the lid
stops it moving towards -x.
"""
from build123d import *


def block(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)

# box: plain tub with an outward flange along each long side
box = block(-35, 35, -20.5, 20.5, 0, 20.3) - block(-32.25, 32.25, -18.25, 18.25, 2.9, 21)
for s in (-1, 1):
    box += block(-35, 35, *sorted((s * 20.5, s * 23)), 16, 18)

# lid: cap that wraps over the flanges and hooks underneath them
lid = block(-35, 37, -25, 25, 20.5, 22.5)
for s in (-1, 1):
    lid += block(-35, 35, *sorted((s * 23.2, s * 25)), 14, 20.5)    # skirt
    lid += block(-35, 35, *sorted((s * 21.3, s * 25)), 14, 15.8)    # hook
lid += block(35.2, 37, -20, 20, 17, 20.5)                           # -x stop on the +x end

result = {"box": box, "lid": lid}
