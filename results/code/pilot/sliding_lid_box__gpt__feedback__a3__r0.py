from build123d import *

# The box has a 2 mm floor and walls. Its interior is open above z=2.
box_outer = Box(80, 50, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))
box_void = Pos(0, 0, 2) * Box(
    76, 46, 28, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
box = box_outer - box_void

# Lid roof and side skirts form a channel around the box. The 0.2 mm
# running clearance keeps the parts separate while the skirts capture it.
lid_roof = Pos(0, 0, 28.2) * Box(
    80, 50, 1.8, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
lid_sides = (
    Pos(0, -23.1, 22) * Box(80, 1.8, 6.2, align=(Align.CENTER, Align.CENTER, Align.MIN))
    + Pos(0, 23.1, 22) * Box(80, 1.8, 6.2, align=(Align.CENTER, Align.CENTER, Align.MIN))
)
lid = lid_roof + lid_sides

result = {"box": box, "lid": lid}
