# BROKEN: Req 5: gussets run up past the screw holes; the 8 mm driver column is blocked from y=8 to about y=17 on both screws (~9 mm of intrusion).
from build123d import *
import math
def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0+x1)/2, (y0+y1)/2, (z0+z1)/2) * Box(x1-x0, y1-y0, z1-z0)
def vcyl(x, y, r, z0, z1):
    return Pos(x, y, (z0+z1)/2) * Cylinder(r, z1-z0)
def ycyl(x, z, r, y0, y1):
    return Pos(x, (y0+y1)/2, z) * (Rot(90, 0, 0) * Cylinder(r, y1-y0))
def yz_prism(pts, x0, x1):
    face = make_face(Polyline(*[(x0, y, z) for y, z in pts], close=True))
    return extrude(face, amount=x1-x0, dir=(1, 0, 0))
part = box(-35, 35, 0, 45, 0, 6) + box(-24, 24, 0, 6, 0, 47)
for sx in (-1, 1):
    part -= ycyl(15*sx, 35, 2.25, -1, 7)
    a, b = sorted((13*sx, 17*sx))
    part += yz_prism([(6, 5), (40, 5), (40, 6), (7, 44), (6, 44)], a, b)    # added after drilling
for sx in (-1, 1):
    part -= vcyl(25*sx, 25, 2.75, -1, 20)
part -= ycyl(0, 35, 8, -1, 46)
result = part
