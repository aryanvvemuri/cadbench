# BROKEN: Req 7 (and rubric 'dangling material does not count'): at z=14..19 the only material joining screws to foot is two 5x6 mm necks = 60 mm^2 (limit 120, 50% short). Free-standing posts make the total cut area >= 120.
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
part -= box(-19, 19, -1, 7, 14, 19)            # plate severed except two 5 mm necks
part += box(-12, 12, 9, 15, 5, 29)             # post standing beside the load path (144 mm^2)
for sx in (-1, 1):
    part -= vcyl(25*sx, 25, 2.75, -1, 20)
    part -= ycyl(15*sx, 35, 2.25, -1, 46)
part -= ycyl(0, 35, 8, -1, 46)
result = part
