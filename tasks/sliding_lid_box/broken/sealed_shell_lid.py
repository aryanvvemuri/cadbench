"""BROKEN (looks right, fails). The lid is a closed hollow shell round the block,
sitting inside a complete box under its lips. The block cannot be put in, and
the shell cannot slide off past the block or the +x end wall (requirements 1, 5
and 10).
"""
from build123d import *


def block(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)

box = block(-37, 37, -23, 23, 0, 25)
box -= block(-34.25, 34.25, -20.25, 20.25, 1.45, 22.5)  # room for the shell
box -= block(-34.25, 34.25, -18.25, 18.25, 22, 26)      # open top between lips

# Two floors share the 3 mm under the block, so each is 1.45 mm with a 0.1 gap.
lid = block(-34.05, 34.05, -20.05, 20.05, 1.55, 22.3)
lid -= block(-32.25, 32.25, -18.25, 18.25, 3.0, 20.5)   # sealed inside

result = {"box": box, "lid": lid}
