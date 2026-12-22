# BREAKS req 7 ("measured in any direction"): a 45 degree notch over x = 17..23 on the top/+y edge comes to
# 1.1 mm from passage B (52% under 2.3) measured diagonally; along every axis there is still > 3 mm.
from build123d import *

def box3(x0, x1, y0, y1, z0, z1):
    return Pos((x0+x1)/2, (y0+y1)/2, (z0+z1)/2) * Box(x1-x0, y1-y0, z1-z0)

def tube(p, q, r=4.0):
    p, q = Vector(*p), Vector(*q)
    d = q - p
    return Solid.make_cylinder(r, d.length, Plane(origin=p, z_dir=d.normalized()))

# passages: a central chamber, port A's dog-leg into it, ports B and C straight into it
JA = (-13, -8, 10)
flow = box3(-12, 9, 1, 16, 6, 24.8)
flow += tube((-31, -8, 10), JA) + tube(JA, (-8, 6, 12)) + Pos(*JA) * (Rot(0, 90, 0) * Sphere(4.0))
flow += tube((31, 8, 20), (8, 8, 20)) + tube((0, 11, 31), (0, 11, 22))

part = box3(-30, 30, -20, 20, 0, 30)
part -= Pos(0, -6, 15) * Cylinder(3.3, 40)
part -= flow
c = 28 + (4 + 1.1) * 2**0.5   # plane y + z = c
pts = [(17, c-35, 35), (17, 25, c-25), (17, 25, 35), (17, c-35, 35)]
part -= extrude(make_face(Polyline(*pts)), amount=6, dir=(1, 0, 0))

result = part.solids()[0] if len(part.solids()) == 1 else part
