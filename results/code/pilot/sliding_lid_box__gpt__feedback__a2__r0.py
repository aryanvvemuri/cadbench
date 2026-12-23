from build123d import *

# Box: 3 mm floor, 2 mm walls, with an internal cavity sized for the block.
outer_box = Box(72, 44, 22, align=(Align.CENTER, Align.CENTER, Align.MIN))
cavity = Pos(0, 0, 3) * Box(64, 36, 19, align=(Align.CENTER, Align.CENTER, Align.MIN))
box = outer_box - cavity

# The lid is a top plate with two downward side rails. Each rail has an
# inward-facing hook that captures the box's upper side edge.
plate = Pos(0, 0, 27) * Box(80, 50, 3, align=(Align.CENTER, Align.CENTER, Align.MIN))
rails = (
    Pos(0, 23.5, 22) * Box(80, 2, 5, align=(Align.CENTER, Align.CENTER, Align.MIN))
    + Pos(0, -23.5, 22) * Box(80, 2, 5, align=(Align.CENTER, Align.CENTER, Align.MIN))
)
hooks = (
    Pos(0, 21.5, 22) * Box(80, 2, 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
    + Pos(0, -21.5, 22) * Box(80, 2, 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
)
lid = plate + rails + hooks

result = {"box": box, "lid": lid}
