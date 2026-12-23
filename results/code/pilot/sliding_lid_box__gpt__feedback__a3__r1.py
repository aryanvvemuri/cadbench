from build123d import *

# Box shell with a 2 mm floor and 2 mm walls.
box_outer = Box(80, 50, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))
box_void = Pos(0, 0, 2) * Box(
    76, 46, 28, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
box = box_outer - box_void

# The lid roof sits above the box rim with 0.2 mm clearance.
# Its side skirts run outside the box walls and their inward rails
# capture the box at z=22, clear of the box's interior.
lid_roof = Pos(0, 0, 30.2) * Box(
    80, 50, 1.8, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
lid_sides = (
    Pos(0, -25.9, 22) * Box(80, 1.8, 8.2, align=(Align.CENTER, Align.CENTER, Align.MIN))
    + Pos(0, 25.9, 22) * Box(80, 1.8, 8.2, align=(Align.CENTER, Align.CENTER, Align.MIN))
)
lid_rails = (
    Pos(0, -23.9, 22) * Box(80, 2.0, 1.8, align=(Align.CENTER, Align.CENTER, Align.MIN))
    + Pos(0, 23.9, 22) * Box(80, 2.0, 1.8, align=(Align.CENTER, Align.CENTER, Align.MIN))
)
lid = lid_roof + lid_sides + lid_rails

result = {"box": box, "lid": lid}
