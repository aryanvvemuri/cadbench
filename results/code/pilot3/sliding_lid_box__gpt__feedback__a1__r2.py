from build123d import *

# Open box with 2 mm floor and walls.
box = Box(80, 50, 22, align=(Align.CENTER, Align.CENTER, Align.MIN))
cavity = Pos(0, 0, 2) * Box(
    76, 46, 20, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
box = box - cavity

# Four exterior guide pads are integral with the box.
for side in (-1, 1):
    for x in (-24, 24):
        pad = Pos(x, side * 24, 22) * Box(
            8, 1.0, 5.8, align=(Align.CENTER, Align.CENTER, Align.MIN)
        )
        box = box + pad

# Build the lid as one connected solid. The full-width roof joins both
# skirts, and the tabs join the skirts along their inner faces.
roof = Pos(0, 0, 28.0) * Box(
    80, 50, 2, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
lid = roof
for side in (-1, 1):
    skirt = Pos(0, side * 23.75, 22.1) * Box(
        80, 1.5, 5.9, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )
    lid = lid + skirt
    for x in (-24, 24):
        tab = Pos(x, side * 22.9, 23.0) * Box(
            8, 1.0, 1.5, align=(Align.CENTER, Align.CENTER, Align.MIN)
        )
        lid = lid + tab

result = {"box": box, "lid": lid}
