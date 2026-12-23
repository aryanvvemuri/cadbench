from build123d import *

def block(x0, x1, y0, y1, z0, z1):
    return Pos(x0, y0, z0) * Box(
        x1 - x0, y1 - y0, z1 - z0,
        align=(Align.MIN, Align.MIN, Align.MIN),
    )

gap = 0.2

# Box body, with side walls that carry the sliding grooves
box = block(-40, 40, -25, 25, 0, 27)

# Cavity for the 64 x 36 x 17 block
box -= block(-32, 32, -18, 18, 3, 21)

# Lid groove, open towards +x and stopped at x = -35
box -= block(-35, 41, -23, 23, 21, 24 + gap)

# Opening between the two hold-down lips
box -= block(-35, 41, -20, 20, 21, 28)

# Lid: a flat plate with a raised finger grip near the +x end
lid = block(-35 + gap, 40, -23 + gap, 23 - gap, 21 + gap, 24)
lid += block(34, 38, -15, 15, 24, 27)

result = {
    "box": box.solids()[0],
    "lid": lid.solids()[0],
}
