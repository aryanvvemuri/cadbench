# Useless by design: the box has no usable interior because its floor is a solid slab.
from build123d import *

# A continuous base joins the corner feet and keeps the box one solid.
box = Box(80, 50, 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
for x in (-34, 34):
    box += Pos(x, 0, 2) * Box(2, 40, 24, align=(Align.CENTER, Align.CENTER, Align.MIN))
for y in (-20, 20):
    box += Pos(0, y, 2) * Box(68, 2, 24, align=(Align.CENTER, Align.CENTER, Align.MIN))

# A roof with skirts surrounds the nominal block region.
lid = Pos(0, 0, 26.2) * Box(80, 50, 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
for y in (-24, 24):
    lid += Pos(0, y, 22.2) * Box(80, 2, 4, align=(Align.CENTER, Align.CENTER, Align.MIN))
for x in (-39, 39):
    lid += Pos(x, 0, 22.2) * Box(2, 46, 4, align=(Align.CENTER, Align.CENTER, Align.MIN))

result = {"box": box, "lid": lid}
