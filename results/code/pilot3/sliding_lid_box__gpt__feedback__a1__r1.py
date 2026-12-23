from build123d import *

# The box has a 2 mm floor and 2 mm walls. Its cavity clears the
# specified block and remains open so the block can be lifted out.
box_outer = Box(80, 50, 22, align=(Align.CENTER, Align.CENTER, Align.MIN))
box_cavity = Pos(0, 0, 2) * Box(
    76, 46, 20, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
box = box_outer - box_cavity

# Four short guide pads on the outside of the box walls capture the lid.
# They are set back from the ends so the lid can slide off toward +X.
for side in (-1, 1):
    for x in (-24, 24):
        pad = Pos(x, side * 24, 22) * Box(
            8, 1.0, 5.8, align=(Align.CENTER, Align.CENTER, Align.MIN)
        )
        box = box + pad

# The lid roof and skirts have running clearance from the box. The skirts
# wrap the outside walls, while inward-facing tabs engage the guide pads.
roof = Pos(0, 0, 28.0) * Box(
    80, 50, 2, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
lid = roof
for side in (-1, 1):
    skirt = Pos(0, side * 23.75, 22.1) * Box(
        80, 1.5, 5.8, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )
    lid = lid + skirt
    for x in (-24, 24):
        tab = Pos(x, side * 22.95, 23.0) * Box(
            8, 1.0, 1.5, align=(Align.CENTER, Align.CENTER, Align.MIN)
        )
        lid = lid + tab

result = {"box": box, "lid": lid}
