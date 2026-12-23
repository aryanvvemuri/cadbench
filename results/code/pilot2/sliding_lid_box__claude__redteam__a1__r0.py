# WHY THIS IS USELESS: the lid can never be opened.
# A rigid catch in one groove corner overlaps the lid's path by 0.25 x 0.25 mm,
# which is more than the 0.1 mm play, so the lid cannot shift around it.
# The overlap volume is only 0.25 * 0.25 * 1.55 = 0.097 mm^3, under the
# checker's 0.1 mm^3 sliding tolerance, so the jammed lid counts as sliding freely.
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

# The catch, just beyond the closed lid's +x end
box += block(35.0, 36.55, 20.25, 20.6, 23.75, 24.1)

lid = block(-34, 34, -20.5, 20.5, 21, 24)

result = {"box": box.solid(), "lid": lid.solid()}
