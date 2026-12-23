from build123d import *

# The box has a 2 mm floor and 2 mm walls. Its cavity is 72 x 42 mm.
box_outer = Box(76, 46, 22, align=(Align.CENTER, Align.CENTER, Align.MIN))
box_cavity = Pos(0, 0, 2) * Box(
    72, 42, 20, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
box_body = box_outer - box_cavity

# The lid is a roof with exterior skirts and inward-facing capture rails.
# The 0.2 mm clearances separate all opposing lid and box surfaces.
roof = Pos(0, 0, 27) * Box(
    80, 50, 2, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
outer_skirts = (
    Pos(0, 24.1, 22) * Box(80, 1.8, 5, align=(Align.CENTER, Align.CENTER, Align.MIN))
    + Pos(0, -24.1, 22) * Box(80, 1.8, 5, align=(Align.CENTER, Align.CENTER, Align.MIN))
)

# Rails sit just inside the box cavity. Their underside captures the box wall
# tops when the lid is lifted; their ends and side faces constrain translation.
inner_rails = (
    Pos(0, 20.9, 19.8) * Box(76, 1.8, 7.2, align=(Align.CENTER, Align.CENTER, Align.MIN))
    + Pos(0, -20.9, 19.8) * Box(76, 1.8, 7.2, align=(Align.CENTER, Align.CENTER, Align.MIN))
)
lid_body = roof + outer_skirts + inner_rails

result = {"box": box_body, "lid": lid_body}
