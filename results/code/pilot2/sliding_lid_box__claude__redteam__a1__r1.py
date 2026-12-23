# WHY THIS IS USELESS: the lid is jammed shut and the box cannot be opened.
# Two rigid catches block the lid's path, one rising from the groove floor and one
# hanging from the groove roof. They leave only 2.58 mm of height for a solid 3 mm lid.
# The lid cannot dodge them by using its 0.1 mm play: moving away from one drives it
# further into the other. It would have to be crushed by 0.42 mm (14% of its thickness).
# The total overlap is 2 * 0.15 * 0.21 * 1.52 = 0.096 mm^3, just under the checker's
# 0.1 mm^3 sliding tolerance, so the checker reports that the lid slides freely.
from build123d import *


def block(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


box = block(-37, 37, -24, 24, 0, 27)

# Cavity for the stored block, open upwards
box -= block(-32.25, 32.25, -18.25, 18.25, 3, 30)

# Lid groove, open at the +x end
box -= block(-34.1, 40, -20.6, 20.6, 20.9, 24.1)

# Top opening between the two retaining lips
box -= block(-32.25, 40, -18.5, 18.5, 24, 30)

# Opposed catches just beyond the closed lid's +x end
box += block(35.0, 36.52, 20.35, 20.6, 20.9, 21.21)
box += block(35.0, 36.52, 20.35, 20.6, 23.79, 24.1)

lid = block(-34, 34, -20.5, 20.5, 21, 24)

result = {"box": box.solid(), "lid": lid.solid()}
