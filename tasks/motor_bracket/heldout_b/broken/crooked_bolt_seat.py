# BREAKS req 3 (bolt head must land on a flat surface): a 1.9 mm high ridge covers one side of the head
# seat of the (25, 25) bolt (from 3.5 mm off the axis), below the z = 8 driver column, so the head sits tilted on it.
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

part = box(-35, 35, 0, 45, 0, 6) + box(-35, 35, 0, 6, 0, 48)
part += gusset(-35, -31) + gusset(31, 35)
part = holes(part)
part += box(21, 29, 28.5, 31.75, 5.9, 7.9)

result = part.solids()[0] if len(part.solids()) == 1 else part
