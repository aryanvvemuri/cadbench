from build123d import *

# The box has a 2 mm floor and 2 mm walls. Its inside is 66 x 41,
# leaving the specified block space unobstructed.
box_outer = Box(70, 45, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))
box_void = Pos(0, 0, 2) * Box(66, 41, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))
box = box_outer - box_void

# Continuous box rails sit just outside the side walls. The lid's
# downward skirts wrap around them with running clearance.
for side in (-1, 1):
    rail = Pos(0, side * 22.0, 25.0) * Box(
        66, 1.5, 3, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )
    box = box + rail

# Roof and skirts are fused by extending the skirts into the roof.
roof = Pos(0, 0, 28) * Box(70, 49, 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
lid = roof
for side in (-1, 1):
    skirt = Pos(0, side * 24.0, 0) * Box(
        70, 1.5, 29, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )
    lid = lid + skirt

result = {"box": box, "lid": lid}
