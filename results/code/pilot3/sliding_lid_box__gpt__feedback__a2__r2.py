from build123d import *

# The box has 2 mm walls and floor, with an open top. Its cavity clears
# the required block and leaves room for the lid's internal guide rails.
box_outer = Box(80, 50, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))
box_cavity = Pos(0, 0, 2) * Box(
    76, 46, 28, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
box = box_outer - box_cavity

# Two continuous rails on the outside of the long box walls capture the lid.
# They stop short of the ends so the lid can slide off in the +x direction.
rail_length = 76
for y in (-25.0, 25.0):
    rail = Pos(0, y, 25) * Box(
        rail_length, 2, 2, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )
    box = box + rail

# The lid is an inverted channel: a 2 mm roof and two deep side skirts.
# Its channel clears the box and rails by 0.2 mm. The open ends allow it to
# slide along x; the skirts hold it down at both ends and on both sides.
lid_outer = Pos(0, 0, 27.2) * Box(
    80, 50, 2.8, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
lid_void = Pos(0, 0, 25.2) * Box(
    79.6, 49.6, 2.8, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
lid = lid_outer - lid_void

result = {"box": box, "lid": lid}
