"""BROKEN (looks right, fails). The right-hand M5 hole at (25, 25) is blind: it
stops 3.5 mm above the underside, so only the left bolt can be fitted
(requirement 2).
"""
from build123d import *


def block(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def ycyl(x, z, d, y0, y1):
    """Cylinder parallel to Y from y0 to y1."""
    return Pos(x, (y0 + y1) / 2, z) * Rot(90, 0, 0) * Cylinder(d / 2, y1 - y0)


def zcyl(x, y, d, z0, z1):
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(d / 2, z1 - z0)


def prism_z(pts, h):
    return extrude(make_face(Polyline(*[(x, y, 0) for x, y in pts], close=True)), amount=h, dir=(0, 0, 1))


# hollow rectangular pedestal under the shaft, open at the bottom
part = block(-13, 13, 0, 16, 0, 27) - block(-9, 9, 4, 12, -1, 23)

# two splayed bolt lugs
lug = [(12, 4), (25, 18.5), (31.5, 18.5), (31.5, 31.5), (21, 31.5), (12, 17)]
part += prism_z(lug, 7)
part += prism_z([(-x, y) for x, y in reversed(lug)], 7)

# motor head: boss round the shaft with two screw ears, 7 mm thick
neck = make_face(Polyline((-13, 0, 23), (13, 0, 23), (15, 0, 35), (-15, 0, 35), close=True))
part += extrude(neck, amount=7, dir=(0, 1, 0))
part += ycyl(0, 35, 23, 0, 7)
part += block(-15, 15, 0, 7, 29, 41) + ycyl(-15, 35, 12, 0, 7) + ycyl(15, 35, 12, 0, 7)

part -= ycyl(0, 35, 15, -1, 46)                      # shaft / coupling bore
for x in (-15, 15):
    part -= ycyl(x, 35, 4.5, -1, 46)                 # M4 motor screws
part -= zcyl(-25, 25, 5.5, -1, 61)                   # M5 base bolts
part -= zcyl(25, 25, 5.5, 3.5, 61)

result = part
