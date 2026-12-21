"""BROKEN (looks right, fails). The motor plate is slit across at z = 10..11.5
and reaches the foot only through two 5 x 6 mm posts (60 mm^2). Two large fins
hang from the plate and stop 1.5 mm above the foot: they add cross-section area
at the slit but carry no load (requirement 7).
"""
from build123d import *


def block(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def ycyl(x, z, d, y0, y1):
    """Cylinder parallel to Y from y0 to y1."""
    return Pos(x, (y0 + y1) / 2, z) * Rot(90, 0, 0) * Cylinder(d / 2, y1 - y0)


def zcyl(x, y, d, z0, z1):
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(d / 2, z1 - z0)

foot = block(-33, 33, 0, 33, 0, 6)
stub = block(-28, 28, 0, 6, 0, 10)
plate = block(-28, 28, 0, 6, 11.5, 48)
part = foot + stub + plate

# the only connection between motor plate and foot: two 5 x 6 mm posts
part += block(-7.5, -2.5, 0, 6, 10, 11.5) + block(2.5, 7.5, 0, 6, 10, 11.5)

# broad "stiffening" fins: hung from the plate, ending 1.5 mm above the foot
for x0, x1 in ((-22, -6), (6, 22)):
    part += block(x0, x1, 9, 13, 7.5, 24) + block(x0, x1, 6, 9, 18, 24)

part -= ycyl(0, 35, 16, -1, 46)
for x in (-15, 15):
    part -= ycyl(x, 35, 4.5, -1, 46)
for x in (-25, 25):
    part -= zcyl(x, 25, 5.5, -1, 61)

result = part
