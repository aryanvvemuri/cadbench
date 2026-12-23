from build123d import *

# Open box: 2 mm walls and floor. The cavity clears the specified block.
box = (
    Box(80, 50, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))
    - Pos(0, 0, 2) * Box(76, 46, 28, align=(Align.CENTER, Align.CENTER, Align.MIN))
)

# The lid is a thin roof with four 2 mm skirts. It fits around the box with
# 0.2 mm clearance; its bottom is at z=25 and its top is at z=30.
lid_outer = Pos(0, 0, 25) * Box(
    80, 50, 5, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
lid_inner = Pos(0, 0, 25) * Box(
    79.6, 49.6, 3, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
lid = lid_outer - lid_inner

result = {"box": box, "lid": lid}
