# BREAKS req 8 (no wall under 3 mm; rubric 2.8 mm): a blind 5 x 4 mm pocket (20 mm^2 floor) in the back
# face of the motor plate leaves a 1.2 mm skin, 57% under the 2.8 mm limit. Everything else is met.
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
part -= box(-2.5, 2.5, -1, 4.8, 15, 19)

result = part.solids()[0] if len(part.solids()) == 1 else part
