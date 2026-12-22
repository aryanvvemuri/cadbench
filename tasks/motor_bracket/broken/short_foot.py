"""BROKEN (honest mistake). The foot was trimmed to end at y = 30.1, leaving only
2.35 mm of material beyond each M5 hole (centre y = 25, radius 2.75) where at
least 3 mm is required (requirement 2). The 10 mm bolt head still seats fully.
"""
from build123d import *


def block(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def ycyl(x, z, d, y0, y1):
    """Cylinder parallel to Y from y0 to y1."""
    return Pos(x, (y0 + y1) / 2, z) * Rot(90, 0, 0) * Cylinder(d / 2, y1 - y0)


def zcyl(x, y, d, z0, z1):
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(d / 2, z1 - z0)


def flange(x0, x1):
    pts = [(x0, 0, 0), (x0, 30.1, 0), (x0, 30.1, 5), (x0, 5, 48), (x0, 0, 48)]
    face = make_face(Polyline(*pts, close=True))
    return extrude(face, amount=x1 - x0, dir=(1, 0, 0))


foot = block(-35, 35, 0, 30.1, 0, 5)
plate = block(-35, 35, 0, 5, 0, 48)
part = foot + plate + flange(-35, -31) + flange(31, 35)

part -= block(-14, 14, -1, 5, 5, 22)                 # lightening window
part -= ycyl(0, 35, 18, -1, 46)                      # shaft / coupling bore
for x in (-15, 15):
    part -= ycyl(x, 35, 4.5, -1, 46)                 # M4 motor screws
for x in (-25, 25):
    part -= zcyl(x, 25, 5.5, -1, 61)                 # M5 base bolts

result = part
