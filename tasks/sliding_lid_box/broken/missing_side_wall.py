"""BROKEN (looks right, fails). The box has no +y side: it is a floor, two end
walls and the -y wall. The lid's deep +y skirt is what closes that side, so the
box cannot hold the block on its own (requirements 1 and 9).
"""
from build123d import *


def block(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)

box = block(-35, 35, -20.5, 18.4, 0, 20.3) - block(-32.25, 32.25, -18.25, 19, 2.9, 21)
box += block(-35, 35, -23, -20.5, 16, 18)               # -y flange
for x0, x1 in ((-35, -32.25), (32.25, 35)):
    box += block(x0, x1, 18.4, 20.6, 16, 18)            # +y ears on the end walls

lid = block(-35, 37, -25, 22.6, 20.5, 22.5)
lid += block(-35, 35, -25, -23.2, 14, 20.5)             # -y skirt
lid += block(-35, 35, -25, -21.3, 14, 15.8)             # -y hook
lid += block(-35, 35, 20.8, 22.6, 0.5, 20.5)            # +y side of the "box"
lid += block(-35, 35, 18.6, 22.6, 14, 15.8)             # +y hook under the ears
lid += block(35.2, 37, -17, 17, 17, 20.5)               # -x stop on the +x end

result = {"box": box, "lid": lid}
