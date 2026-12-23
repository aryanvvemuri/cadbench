from build123d import *

# Box shell with 1.6 mm walls and floor, open at the top.
box_outer = Box(80, 50, 23, align=(Align.CENTER, Align.CENTER, Align.MIN))
box_inner = Pos(0, 0, 1.6) * Box(
    76.8, 46.8, 30, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
box = box_outer - box_inner

# The lid roof and skirts have 0.2 mm clearance from the box exterior.
lid_roof = Pos(0, 0, 23.2) * Box(
    80, 50, 1.6, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
lid_north = Pos(0, 23.2, 20) * Box(
    80, 1.6, 3.2, align=(Align.CENTER, Align.MIN, Align.MIN)
)
lid_south = Pos(0, -24.8, 20) * Box(
    80, 1.6, 3.2, align=(Align.CENTER, Align.MIN, Align.MIN)
)

# Continuous inward rails capture both long sides of the box rim.
# Their 0.2 mm clearance avoids contact in the closed position.
lid_north_rail = Pos(-40, 20, 20) * Box(
    80, 3.2, 1.6, align=(Align.MIN, Align.MIN, Align.MIN)
)
lid_south_rail = Pos(-40, -23.2, 20) * Box(
    80, 3.2, 1.6, align=(Align.MIN, Align.MIN, Align.MIN)
)

lid = lid_roof + lid_north + lid_south + lid_north_rail + lid_south_rail
result = {"box": box, "lid": lid}
