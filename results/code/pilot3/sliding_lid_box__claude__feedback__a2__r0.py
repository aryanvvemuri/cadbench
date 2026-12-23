from build123d import *

def block(x0, x1, y0, y1, z0, z1):
    return Pos(x0, y0, z0) * Box(
        x1 - x0, y1 - y0, z1 - z0, align=(Align.MIN, Align.MIN, Align.MIN)
    )

# Outer shell of the box
box = block(-40, 40, -25, 25, 0, 30)

# Cavity for the block, up to the ledges that carry the lid (z = 22)
box -= block(-32.2, 32.2, -18.2, 18.2, 3, 22)

# Lid groove, open towards +x
box -= block(-36.2, 41, -22.2, 22.2, 22, 25.4)

# Top opening between the two retaining lips; also removes the middle of the ledge level
box -= block(-33, 41, -19, 19, 22, 31)

# Lid: flat plate, 0.2 mm clearance to the groove
lid = block(-36, 40, -22, 22, 22.2, 25.2)

result = {"box": box.solid(), "lid": lid.solid()}
