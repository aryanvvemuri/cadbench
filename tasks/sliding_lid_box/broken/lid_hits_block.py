"""BROKEN (looks right, fails). A blade hangs from the lid behind the -x end of
the block. A narrow slit in the +x end wall (backed by a flap on the lid) lets
the empty box's lid slide off freely, but with the block inside the blade runs
into it, so the lid cannot go on or off (requirement 10). The slit is a
necessary part of this fault.
"""
from build123d import *


def block(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)

box = block(-39, 37, -23, 23, 0, 27)
box -= block(-35, 32.25, -18.25, 18.25, 2.9, 28)        # cavity, roomy at -x
box -= block(-37.2, 38, -20.7, 20.7, 20.3, 23.2)        # lid grooves, open at +x
box -= block(32.25, 38, -18.25, 18.25, 20.3, 28)        # +x end lowered under the lid
box -= block(32, 38, -1.1, 1.1, 9.8, 21)                # slit for the blade

lid = block(-37, 39, -20.5, 20.5, 20.5, 23)
lid += block(-34.4, -32.4, -0.9, 0.9, 10, 20.5)         # blade behind the block
lid += block(37.2, 39, -6, 6, 8, 20.5)                  # flap over the slit

result = {"box": box, "lid": lid}
