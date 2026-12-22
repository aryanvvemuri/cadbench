# BROKEN: Req 3 / rubric 'head has nothing flat to clamp': both M5 holes are 90-degree countersunk to 11.5 mm at the top, so a 10 mm head lands on a cone; flat seat area 0.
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
part = box(-35, 35, 0, 45, 0, 8) + box(-24, 24, 0, 6, 0, 47)
for x0, x1 in ((-19, -15.5), (15.5, 19)):
    part += yz_prism([(5, 5), (35, 5), (35, 8), (6, 28), (5, 28)], x0, x1)
for sx in (-1, 1):
    part -= Pos(25*sx, 25, 6.5) * Cone(2.75, 5.75, 3)
    part -= vcyl(25*sx, 25, 5.75, 8, 9)
for sx in (-1, 1):
    part -= vcyl(25*sx, 25, 2.75, -1, 20)
    part -= ycyl(15*sx, 35, 2.25, -1, 46)
part -= ycyl(0, 35, 8, -1, 46)
result = part
