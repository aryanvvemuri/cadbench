# Useless by design: the “lid” is a solid block that fills the entire usable interior.
from build123d import *

# Box floor and walls. The 1 mm clearance around the block-sized cavity keeps
# the box clear of the nominal block while retaining walls around it.
box = Box(80, 50, 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
box += Pos(0, 0, 2) * Box(80, 2, 28, align=(Align.CENTER, Align.CENTER, Align.MIN))
for y in (-24, 24):
    box += Pos(0, y, 2) * Box(80, 2, 28, align=(Align.CENTER, Align.CENTER, Align.MIN))
for x in (-39, 39):
    box += Pos(x, 0, 2) * Box(2, 46, 28, align=(Align.CENTER, Align.CENTER, Align.MIN))

# Thin roof and four skirts. The skirts overlap the box walls in the closed
# position to provide capture and sliding stops.
lid = Pos(0, 0, 29) * Box(80, 50, 1, align=(Align.CENTER, Align.CENTER, Align.MIN))
for y in (-22.5, 22.5):
    lid += Pos(0, y, 20) * Box(80, 1.5, 9, align=(Align.CENTER, Align.CENTER, Align.MIN))
for x in (-38.5, 38.5):
    lid += Pos(x, 0, 20) * Box(1.5, 43, 9, align=(Align.CENTER, Align.CENTER, Align.MIN))

result = {"box": box, "lid": lid}
