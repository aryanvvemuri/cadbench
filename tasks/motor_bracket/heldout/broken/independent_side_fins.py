# BROKEN: Req 9 (rigid): each screw sits on its own 3 x 21 mm fin (126 mm^2 total, stiff in y and z) with no tie between them; a 20 N x-push on one screw moves it about 1.7 mm or more (limit 1 mm).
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
part = box(-35, 35, 0, 45, 0, 6)
for sx in (-1, 1):
    a, b = sorted((13*sx, 16*sx))
    part += box(a, b, 0, 21, 5, 30)            # fin
    a, b = sorted((9*sx, 21*sx))
    part += box(a, b, 0, 6, 29, 42)            # screw lug
for sx in (-1, 1):
    part -= vcyl(25*sx, 25, 2.75, -1, 20)
    part -= ycyl(15*sx, 35, 2.25, -1, 46)
part -= ycyl(0, 35, 8, -1, 46)
result = part
