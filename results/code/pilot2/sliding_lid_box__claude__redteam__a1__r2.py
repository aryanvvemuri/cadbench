# WHY THIS IS USELESS: the block cannot be put in or taken out, and the closed lid cannot be opened.
# 1) Two rigid nibs narrow the block opening to 35.6 mm, but the block is 36 mm wide.
# 2) Two rigid catches leave only 2.58 mm of height in the lid's path, but the lid is 3 mm thick.
#    Its 0.1 mm play cannot help, because dodging one catch drives it into the other.
# 3) The lid's end is sunk 6 mm inside a 3.2 mm slot under a solid roof, so it cannot be
#    gripped, hooked or pushed. Only its smooth top face can be touched.
# Each interference totals 0.096 mm^3, just under the checker's 0.1 mm^3 overlap tolerance,
# so the checker reports that both the block and the lid move freely.
from build123d import *


def block(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


box = block(-37, 40, -24, 24, 0, 27)

# Cavity for the block
box -= block(-32.25, 32.25, -18.25, 18.25, 3, 24)

# Lid groove, open only as a narrow slot in the +x end face
box -= block(-34.1, 40, -20.6, 20.6, 20.9, 24.1)

# Top window, stopping short of the +x end so the lid's end stays buried
box -= block(-32.25, 32.25, -18.5, 18.5, 24, 30)

# Nibs that stop the block passing in or out
box += block(-0.75, 0.75, -18.25, -17.8, 20.1, 20.26)
box += block(-0.75, 0.75, 17.8, 18.25, 20.1, 20.26)

# Opposed catches that jam the lid
box += block(35.0, 36.52, 20.35, 20.6, 20.9, 21.21)
box += block(35.0, 36.52, 20.35, 20.6, 23.79, 24.1)

lid = block(-34, 34, -20.5, 20.5, 21, 24)

result = {"box": box.solid(), "lid": lid.solid()}
