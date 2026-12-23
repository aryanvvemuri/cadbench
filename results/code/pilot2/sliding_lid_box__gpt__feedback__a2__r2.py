from build123d import *

# Open box: 1.6 mm floor and walls, with the required block space inside.
box_outer = Box(80, 50, 21.6, align=(Align.CENTER, Align.CENTER, Align.MIN))
box_inner = Pos(0, 0, 1.6) * Box(
    76.8, 46.8, 21, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
box = box_outer - box_inner

# Lid roof covers the open top. Its side skirts sit 0.2 mm outside the box.
lid_roof = Pos(0, 0, 21.8) * Box(
    80, 50, 1.6, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
lid_north = Pos(0, 24.8, 18.6) * Box(
    80, 1.6, 3.2, align=(Align.CENTER, Align.MIN, Align.MIN)
)
lid_south = Pos(0, -26.4, 18.6) * Box(
    80, 1.6, 3.2, align=(Align.CENTER, Align.MIN, Align.MIN)
)

# Inward rails capture the box rim with 0.2 mm vertical clearance.
lid_north_rail = Pos(-40, 20, 20.2) * Box(
    80, 3.2, 1.6, align=(Align.MIN, Align.MIN, Align.MIN)
)
lid_south_rail = Pos(-40, -23.2, 20.2) * Box(
    80, 3.2, 1.6, align=(Align.MIN, Align.MIN, Align.MIN)
)

lid = lid_roof + lid_north + lid_south + lid_north_rail + lid_south_rail
result = {"box": box, "lid": lid}
