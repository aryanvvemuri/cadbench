"""BROKEN (looks right, fails). The motor plate is carried on two long slender
L-shaped arms: forward-reaching beams 3.8 mm deep on posts at the far end of the
foot. The section is just over 120 mm^2, but a 20 N push on a screw moves it far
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


foot = block(-33, 33, 0, 43, 0, 6)
plate = block(-22, 22, 0, 6, 22, 48)
part = foot + plate

t = 3.8
for x0, x1 in ((-19, -1.5), (1.5, 19)):
    part += block(x0, x1, 41 - t, 41, 6, 26)          # post
    part += block(x0, x1, 0, 41, 26 - t, 26)          # long beam to the plate

part -= ycyl(0, 35, 16, -1, 46)                      # shaft / coupling bore
for x in (-15, 15):
    part -= ycyl(x, 35, 4.5, -1, 46)                 # M4 motor screws
for x in (-25, 25):
    part -= zcyl(x, 25, 5.5, -1, 61)                 # M5 base bolts

result = part
