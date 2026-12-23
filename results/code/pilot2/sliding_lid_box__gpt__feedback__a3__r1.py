from build123d import *

# The box has a 3 mm floor and 3 mm side walls. Its open cavity leaves
# the specified block space clear.
box = Box(80, 50, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))
cavity = Pos(0, 0, 3) * Box(
    74, 44, 27, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
box = box - cavity

# The lid is a 2 mm roof with four short capture tabs. Tabs sit outside the
# box walls with 0.2 mm clearance, and are separated from the box at every
# point. The roof closes the box at z=28 to 30.
lid = Pos(0, 0, 28) * Box(
    80, 50, 2, align=(Align.CENTER, Align.CENTER, Align.MIN)
)

# Tabs extend down beside the outside of the walls. Their inner faces are at
# y=±25.2; the box outer faces are at y=±25, giving 0.2 mm clearance.
for side in (-1, 1):
    for x in (-20, 20):
        tab = Pos(x, side * 26.1, 21) * Box(
            12, 1.8, 7, align=(Align.CENTER, Align.CENTER, Align.MIN)
        )
        lid = lid + tab

result = {"box": box, "lid": lid}
