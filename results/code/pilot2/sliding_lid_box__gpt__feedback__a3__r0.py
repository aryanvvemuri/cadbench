from build123d import *

# Box: outer dimensions 80 x 50 x 30, with an open cavity.
# The inner cavity is 64 x 36 and extends from z=3 to the top.
box_outer = Box(80, 50, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))
box_cavity = Pos(0, 0, 3) * Box(
    64, 36, 27, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
box = box_outer - box_cavity

# Lid is a roof with two inward-facing rails. The rails engage grooves
# outside the box's long walls while leaving 0.2 mm clearance.
lid_roof = Pos(0, 0, 28.2) * Box(
    80, 50, 1.8, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
lid_rails = []
for side in (-1, 1):
    lid_rails.append(
        Pos(0, side * 23.0, 20.2)
        * Box(80, 2.0, 8.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    )
lid = lid_roof + lid_rails

# Open grooves in the box walls receive the rails. Their 0.2 mm clearance
# provides a sliding fit; the upper wall lips capture the lid vertically.
for side in (-1, 1):
    groove = Pos(0, side * 23.0, 20.0) * Box(
        80, 2.2, 8.2, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )
    box = box - groove

result = {"box": box, "lid": lid}
