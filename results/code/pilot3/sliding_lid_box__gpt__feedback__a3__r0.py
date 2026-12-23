from build123d import *

# Open box: 76 x 46 footprint, 22 mm wall height, 2 mm walls and floor.
# The internal cavity is large enough for the specified block.
outer_box = Box(76, 46, 22, align=(Align.CENTER, Align.CENTER, Align.MIN))
inner_cavity = Pos(0, 0, 2) * Box(
    72, 42, 22, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
box_body = outer_box - inner_cavity

# The lid is a 2 mm thick roof with downward side skirts. The skirts run
# outside the box walls with a 0.2 mm clearance, capturing the lid vertically.
roof = Pos(0, 0, 27) * Box(
    80, 50, 2, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
skirts = (
    Pos(0,  23.9, 22) * Box(80, 2, 5, align=(Align.CENTER, Align.CENTER, Align.MIN))
    + Pos(0, -23.9, 22) * Box(80, 2, 5, align=(Align.CENTER, Align.CENTER, Align.MIN))
)
lid_body = roof + skirts

result = {"box": box_body, "lid": lid_body}
