"""BROKEN (honest mistake). The right-hand brace was moved out under the motor
screw and runs 2 mm up over the bottom of the 7 mm head seat at (15, 35)
(head spans z 31.5..38.5, brace reaches z = 33.5 at the plate face), so that
screw head cannot sit flat (requirement 5). The brace drops below the 8 mm
driver column before y = 8, so only the seat is affected.
"""
from build123d import *


def block(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def ycyl(x, z, d, y0, y1):
    """Cylinder parallel to Y from y0 to y1."""
    return Pos(x, (y0 + y1) / 2, z) * Rot(90, 0, 0) * Cylinder(d / 2, y1 - y0)


def zcyl(x, y, d, z0, z1):
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(d / 2, z1 - z0)


def brace(x0, x1, pts):
    face = make_face(Polyline(*[(x0, y, z) for y, z in pts], close=True))
    return extrude(face, amount=x1 - x0, dir=(1, 0, 0))


foot = block(-33, 33, 0, 33, 0, 6)
plate = block(-22, 22, 0, 6, 0, 48)
part = foot + plate
part += brace(-10.5, -6.5, [(6, 6), (30, 6), (6, 28)])
part += brace(11.5, 18.5, [(6, 6), (30, 6), (7.6, 31), (6, 33.5)])

part -= ycyl(0, 35, 16, -1, 46)                      # shaft / coupling bore
for x in (-15, 15):
    part -= ycyl(x, 35, 4.5, -1, 46)                 # M4 motor screws
for x in (-25, 25):
    part -= zcyl(x, 25, 5.5, -1, 61)                 # M5 base bolts

result = part
