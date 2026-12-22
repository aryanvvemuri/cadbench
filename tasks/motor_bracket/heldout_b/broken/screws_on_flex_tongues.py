# BREAKS req 9 (a 20 N push on one screw hole moves it < 1 mm): each motor screw sits on its own long
# tongue (3.1 mm thick root, hinged only near z = 57), freed from the plate by 1 mm slots. Deflection is
# well over 1.25 mm in y. Screw pads are 4 mm thick at the screws, so other requirements still hold.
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

part = box(-35, 35, 0, 45, 0, 6) + box(-35, 35, 0, 6, 0, 60)
part += gusset(-35, -31) + gusset(31, 35)
for s in (-1, 1):
    cx = 15*s
    # thin the tongue from the front: 4 mm at the screw pad, 3.1 mm above it
    part -= box(cx-5.5, cx+5.5, 4, 7, 29.5, 41)
    part -= box(cx-5.5, cx+5.5, 3.1, 7, 41, 56.5)
    for dx in (-6, 6):
        part -= box(cx+dx-0.5, cx+dx+0.5, -1, 7, 28.5, 56.5)
    part -= box(cx-6.5, cx+6.5, -1, 7, 28.5, 29.5)
part -= box(-9, 9, -1, 7, 28.5, 56.5)   # open window between the tongues (shaft goes through it)
part = holes(part)

result = part.solids()[0] if len(part.solids()) == 1 else part
