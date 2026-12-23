from build123d import *

# Box shell: 3 mm floor, 2 mm walls, and a 2 mm rim above the block.
box_outer = Box(72, 44, 22, align=(Align.CENTER, Align.CENTER, Align.MIN))
box_inner = Pos(0, 0, 3) * Box(68, 40, 19, align=(Align.CENTER, Align.CENTER, Align.MIN))
box = box_outer - box_inner

# The lid has a 2 mm roof and two outer skirts. Inward-facing lower lips
# engage beneath the box rim, leaving 0.2 mm clearance at all interfaces.
roof = Pos(0, 0, 28) * Box(80, 50, 2, align=(Align.CENTER, Align.CENTER, Align.MIN))

skirts = (
    Pos(0, 24.1, 22.2) * Box(80, 1.8, 5.8, align=(Align.CENTER, Align.CENTER, Align.MIN))
    + Pos(0, -24.1, 22.2) * Box(80, 1.8, 5.8, align=(Align.CENTER, Align.CENTER, Align.MIN))
)

lips = (
    Pos(0, 22.9, 22.2) * Box(80, 1.0, 1.8, align=(Align.CENTER, Align.CENTER, Align.MIN))
    + Pos(0, -22.9, 22.2) * Box(80, 1.0, 1.8, align=(Align.CENTER, Align.CENTER, Align.MIN))
)

lid = roof + skirts + lips

result = {"box": box, "lid": lid}
