from build123d import *

def block(x0, x1, y0, y1, z0, z1):
    return Pos(x0, y0, z0) * Box(
        x1 - x0, y1 - y0, z1 - z0,
        align=(Align.MIN, Align.MIN, Align.MIN),
    )

# Box body, with side walls that carry the lid rails
box = block(-40, 40, -25, 25, 0, 28)

# Storage cavity for the block, with 0.2 mm side clearance
box -= block(-32.2, 32.2, -18.2, 18.2, 3, 21)

# Lid groove: closed at -x, open at +x
box -= block(-36, 41, -22.2, 22.2, 21, 24.2)

# Top opening between the two retaining lips (wider than the block)
box -= block(-36, 41, -19, 19, 24.2, 29)

# Flat sliding lid, with 0.2 mm clearance in the groove
lid = block(-35.8, 40, -22, 22, 21.2, 24)

result = {"box": box.solid(), "lid": lid.solid()}
