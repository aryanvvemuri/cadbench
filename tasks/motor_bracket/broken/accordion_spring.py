"""BROKEN (looks right, fails). The motor plate reaches the foot only through a
folded serpentine of 3.4 mm strips, 38 mm wide. Every horizontal cut has well
over 120 mm^2, but the folds are a spring: a 20 N push on a screw moves it far
more than 1 mm (requirement 9).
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
plate = block(-22, 22, 0, 6, 23, 48)
part = foot + plate

t = 3.4
# three flat strips joined alternately at the far (y = 27) and near (y = 0) ends
for z in (7.6, 13.0, 18.4):
    part += block(-19, 19, 0, 27, z, z + t)
part += block(-19, 19, 27 - 3.8, 27, 6, 7.6)          # foot -> strip 1
part += block(-19, 19, 0, 3.8, 7.6 + t, 13.0)         # strip 1 -> strip 2
part += block(-19, 19, 27 - 3.8, 27, 13.0 + t, 18.4)  # strip 2 -> strip 3
part += block(-19, 19, 0, 3.8, 18.4 + t, 23)          # strip 3 -> motor plate

part -= ycyl(0, 35, 16, -1, 46)                      # shaft / coupling bore
for x in (-15, 15):
    part -= ycyl(x, 35, 4.5, -1, 46)                 # M4 motor screws
for x in (-25, 25):
    part -= zcyl(x, 25, 5.5, -1, 61)                 # M5 base bolts

result = part
