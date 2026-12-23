from build123d import *

# Box: 1.8 mm floor and walls, open at the top.
box_outer = Box(80, 50, 22, align=(Align.CENTER, Align.CENTER, Align.MIN))
box_cavity = Pos(0, 0, 1.8) * Box(
    76.4, 46.4, 22, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
box = box_outer - box_cavity

# Lid roof with four downward skirts. The skirts clear the outer box walls.
# Inward-facing tabs on both long skirts engage beneath the box's upper rim.
lid = Pos(0, 0, 28.2) * Box(80, 50, 1.8)
for y in (-23.9, 23.9):
    lid += Pos(0, y, 24.9) * Box(80, 1.8, 5.8)
for x in (-38.9, 38.9):
    lid += Pos(x, 0, 24.9) * Box(1.8, 46.0, 5.8)

# Four tabs per long side hold the lid down at both ends while leaving
# clearance from the box's outer side faces.
for y in (-22.85, 22.85):
    for x in (-20.5, 20.5):
        lid += Pos(x, y, 21.85) * Box(8.0, 2.0, 1.8)

result = {"box": box, "lid": lid}
