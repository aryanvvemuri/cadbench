from build123d import *


def block(x0, x1, y0, y1, z0, z1):
    return Pos(x0, y0, z0) * Box(
        x1 - x0, y1 - y0, z1 - z0,
        align=(Align.MIN, Align.MIN, Align.MIN),
    )


# Box: the cavity holds the block, and a side-grooved channel captures the lid.
box = block(-40, 40, -25, 25, 0, 30)
box -= block(-32, 32, -18, 18, 3, 31)          # block cavity
box -= block(-32, 40, -18.5, 18.5, 24.2, 31)   # opening above the lid
box -= block(-35, 40, -21, 21, 20.8, 24.2)     # lid groove, open towards +x

# Lid: a flat plate with 0.2 mm clearance, plus a raised thumb grip at the +x end.
lid = block(-34.8, 40, -20.8, 20.8, 21, 24)
lid += block(34, 38, -12, 12, 24, 28)

result = {"box": box.solid(), "lid": lid.solid()}
