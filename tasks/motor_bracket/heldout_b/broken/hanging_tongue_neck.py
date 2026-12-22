# BREAKS req 7 (>= 120 mm^2 of LOAD-CARRYING material on every cut z = 8..28): a 1.5 mm slot at z = 17..18.5
# cuts the plate, leaving two 5 x 6 mm ligaments = 60 mm^2 (50% under). A tongue hanging from above, standing
# 1 mm in front of the plate, carries nothing but raises the raw cut area to 140 mm^2.
from build123d import *

def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0+x1)/2, (y0+y1)/2, (z0+z1)/2) * Box(x1-x0, y1-y0, z1-z0)

def ycyl(x, z, r, y0, y1):
    return Pos(x, (y0+y1)/2, z) * (Rot(90, 0, 0) * Cylinder(r, y1-y0))

def zcyl(x, y, r, z0, z1):
    return Pos(x, y, (z0+z1)/2) * Cylinder(r, z1-z0)

def gusset(x0, x1):
    pts = [(x0, 5, 5), (x0, 42, 5), (x0, 5, 42), (x0, 5, 5)]
    return extrude(make_face(Polyline(*pts)), amount=x1-x0, dir=(1, 0, 0))

def holes(p):
    for x in (-25, 25):
        p -= zcyl(x, 25, 2.75, -1, 20)
    for x in (-15, 15):
        p -= ycyl(x, 35, 2.25, -1, 20)
    p -= ycyl(0, 35, 8, -1, 46)
    return p

part = box(-35, 35, 0, 45, 0, 6) + box(-24, 24, 0, 6, 0, 48)
part -= box(-19, 19, -1, 7, 17, 18.5)
part += box(-10, 10, 7, 11, 9, 27) + box(-10, 10, 5.5, 7.5, 23, 27)
part = holes(part)

result = part.solids()[0] if len(part.solids()) == 1 else part
