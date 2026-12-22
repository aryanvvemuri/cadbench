"""BROKEN (looks right, fails). The underside of the box is relieved by 1.2 mm
except for a 5 mm centre rail, so it touches the table only along that rail and
rocks (requirement 12).
"""
from build123d import *


def block(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)

box = block(-37, 37, -23, 23, 0, 27)
box -= block(-32.25, 32.25, -18.25, 18.25, 3.0, 28)     # cavity
box -= block(-35.2, 38, -20.7, 20.7, 20.3, 23.2)        # lid grooves, open at +x
box -= block(32.25, 38, -18.25, 18.25, 20.3, 28)        # +x end lowered under the lid
box -= block(-38, 38, 2.5, 24, -1, 1.2)
box -= block(-38, 38, -24, -2.5, -1, 1.2)

lid = block(-35, 37, -20.5, 20.5, 20.5, 23)

result = {"box": box, "lid": lid}
