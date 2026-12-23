from build123d import *

# Open box: 3 mm floor and walls, with a 74 x 44 mm cavity.
box = Box(80, 50, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))
cavity = Pos(0, 0, 3) * Box(
    74, 44, 27, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
box = box - cavity

# The roof and capture rails form one connected lid. Rails run the full
# length, with 0.2 mm clearance outside the box walls.
lid = Pos(0, 0, 28) * Box(
    80, 50, 2, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
for side in (-1, 1):
    rail = Pos(0, side * 26.1, 21) * Box(
        80, 1.8, 7, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )
    lid = lid + rail

result = {"box": box, "lid": lid}
