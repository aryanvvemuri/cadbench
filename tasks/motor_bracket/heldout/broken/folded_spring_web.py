# BROKEN: Req 9 (rigid): plate hangs on a 3-leg folded strip (38 x 3.5 mm, 133 mm^2 so req 7 area is met); screw holes move several mm under 20 N (limit 1 mm).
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
part += box(-19, 19, 41.5, 45, 5, 13.5)        # riser A
part += box(-19, 19, 9, 45, 10, 13.5)          # leg 1
part += box(-19, 19, 9, 12.5, 10, 20)          # riser B
part += box(-19, 19, 9, 45, 16.5, 20)          # leg 2
part += box(-19, 19, 41.5, 45, 16.5, 26.5)     # riser C
part += box(-19, 19, 0, 45, 23, 26.5)          # leg 3
part += box(-22, 22, 0, 6, 23, 47)             # motor plate
for sx in (-1, 1):
    part -= vcyl(25*sx, 25, 2.75, -1, 20)
    part -= ycyl(15*sx, 35, 2.25, -1, 46)
part -= ycyl(0, 35, 8, -1, 46)
result = part
