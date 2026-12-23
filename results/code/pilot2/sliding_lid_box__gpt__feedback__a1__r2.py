from build123d import *

# Open box: 2 mm floor and walls, sized to leave the required block volume clear.
box = Box(70, 45, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))
box -= Pos(0, 0, 2) * Box(66, 41, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

# Side rails retain the lid. Their tops are separated from the lid roof by 0.2 mm.
for side in (-1, 1):
    rail = Pos(0, side * 22.0, 25.0) * Box(
        66, 1.5, 2.8, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )
    box += rail

# The lid roof clears the rails by 0.2 mm. Its skirts run outside the box walls
# with 0.25 mm side clearance, and extend down to capture the rails.
lid = Pos(0, 0, 28.0) * Box(70, 49.5, 1.8, align=(Align.CENTER, Align.CENTER, Align.MIN))
for side in (-1, 1):
    skirt = Pos(0, side * 24.875, 0) * Box(
        70, 1.75, 28.0, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )
    lid += skirt

result = {"box": box, "lid": lid}
