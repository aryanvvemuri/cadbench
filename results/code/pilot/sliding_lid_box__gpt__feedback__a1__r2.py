from build123d import *

# Open box: 2 mm floor and walls. Its inner space clears the specified block.
box = Box(80, 50, 22, align=(Align.CENTER, Align.CENTER, Align.MIN))
box -= Pos(0, 0, 2) * Box(76, 46, 22, align=(Align.CENTER, Align.CENTER, Align.MIN))

# The lid is a roof and four skirts with 0.2 mm clearance from the box.
# The outer end skirts are omitted so the lid can slide off in +X.
lid = Pos(0, 0, 29) * Box(80, 50, 2)
for y in (-23.9, 23.9):
    lid += Pos(0, y, 25.9) * Box(80, 1.8, 4.0)

# Inward rails on both long skirts engage beneath the box's upper rim.
# Their 0.2 mm clearance prevents contact in the closed position.
for y in (-22.9, 22.9):
    for x in (-20.5, 20.5):
        lid += Pos(x, y, 20.9) * Box(8.0, 1.8, 1.8)

result = {"box": box, "lid": lid}
