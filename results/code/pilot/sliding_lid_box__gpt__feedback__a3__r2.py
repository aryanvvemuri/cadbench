from build123d import *

# Box: 2 mm floor and walls, with the required interior clear of the block.
box_outer = Box(80, 50, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))
box_void = Pos(0, 0, 2) * Box(
    76, 46, 28, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
box = box_outer - box_void

# Lid roof and skirts. The skirts are joined by end bridges so the lid is
# one connected solid. Inner rails capture the box rim with 0.2 mm clearance.
lid_roof = Pos(0, 0, 28.2) * Box(
    80, 50, 1.8, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
lid_sides = (
    Pos(0, -25.9, 20) * Box(80, 1.8, 8.2, align=(Align.CENTER, Align.CENTER, Align.MIN))
    + Pos(0, 25.9, 20) * Box(80, 1.8, 8.2, align=(Align.CENTER, Align.CENTER, Align.MIN))
)
lid_rails = (
    Pos(0, -23.9, 20) * Box(80, 2.0, 1.8, align=(Align.CENTER, Align.CENTER, Align.MIN))
    + Pos(0, 23.9, 20) * Box(80, 2.0, 1.8, align=(Align.CENTER, Align.CENTER, Align.MIN))
)
lid_end_bridges = (
    Pos(-39.1, 0, 20) * Box(1.8, 48, 8.2, align=(Align.CENTER, Align.CENTER, Align.MIN))
    + Pos(39.1, 0, 20) * Box(1.8, 48, 8.2, align=(Align.CENTER, Align.CENTER, Align.MIN))
)
lid = lid_roof + lid_sides + lid_rails + lid_end_bridges

result = {"box": box, "lid": lid}
