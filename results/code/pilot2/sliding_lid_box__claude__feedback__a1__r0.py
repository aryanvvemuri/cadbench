from build123d import *

def block(x0, x1, y0, y1, z0, z1):
    return Pos(x0, y0, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=(Align.MIN, Align.MIN, Align.MIN))

# Box body with the block cavity (floor top at z = 3)
box = block(-40, 40, -25, 25, 0, 28)
box -= block(-32, 32, -18, 18, 3, 35)

# Lid channel, open towards +x, with a stop at the -x end.
# The +x wall ends at z = 22 so the lid can pass over it.
box -= block(-36.2, 41, -21.3, 21.3, 22, 25.3)

# Opening between the two retaining lips
box -= block(-36.2, 41, -18.5, 18.5, 25.2, 35)

# Sliding lid plate with a raised finger grip between the lips
lid = block(-36, 40, -21, 21, 22.2, 25)
lid += block(30, 34, -12, 12, 25, 27)

result = {"box": box.solids()[0], "lid": lid.solids()[0]}
