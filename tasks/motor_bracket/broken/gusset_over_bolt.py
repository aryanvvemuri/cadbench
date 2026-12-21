"""BROKEN (honest mistake). Gussets were moved out to the plate edges
(x = +/-18.5..22.5). They now overlap the 11 mm driver column of both M5 bolts
by 3 mm, well above z = 8, so a straight driver cannot reach the bolt heads
(requirement 3).
"""
from build123d import *


def block(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def ycyl(x, z, d, y0, y1):
    """Cylinder parallel to Y from y0 to y1."""
    return Pos(x, (y0 + y1) / 2, z) * Rot(90, 0, 0) * Cylinder(d / 2, y1 - y0)


def zcyl(x, y, d, z0, z1):
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(d / 2, z1 - z0)


def gusset(x0, x1):
    pts = [(x0, 6, 6), (x0, 30, 6), (x0, 6, 28)]
    face = make_face(Polyline(*pts, close=True))
    return extrude(face, amount=x1 - x0, dir=(1, 0, 0))


foot = block(-33, 33, 0, 33, 0, 6)
plate = block(-22.5, 22.5, 0, 6, 0, 48)
part = foot + plate + gusset(-22.5, -18.5) + gusset(18.5, 22.5)

part -= ycyl(0, 35, 16, -1, 46)                      # shaft / coupling bore
for x in (-15, 15):
    part -= ycyl(x, 35, 4.5, -1, 46)                 # M4 motor screws
for x in (-25, 25):
    part -= zcyl(x, 25, 5.5, -1, 61)                 # M5 base bolts

result = part
