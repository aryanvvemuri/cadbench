from build123d import *

def block(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)

# Box body: floor top at z=3, walls rising to z=27
box = block(-36, 36, -23, 23, 0, 27)

# Cavity for the block, with 0.1 mm side clearance
box -= block(-32.1, 32.1, -18.1, 18.1, 3, 28)

# Lid channel, open towards +x; it also lowers the +x end wall to z=20.8
box -= block(-34.2, 41, -20.5, 20.5, 20.8, 24.2)

# Top opening between the retaining lips, open towards +x
box -= block(-32.1, 41, -18.5, 18.5, 24.2, 28)

# Lid: sliding plate with a finger grip just beyond the +x end of the box
lid = block(-34, 38.5, -20.3, 20.3, 21, 24)
lid += block(36.5, 38.5, -15, 15, 24, 27)

result = {"box": box.solid(), "lid": lid.solid()}
