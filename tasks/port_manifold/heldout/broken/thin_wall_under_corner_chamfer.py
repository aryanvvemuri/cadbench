# BROKEN: Req 7: a three-way chamfer on the bottom back right corner leaves about 1.6 mm between the port B passage and the outside, measured along the (1,1,-1) body diagonal (2.5 required, ~35% thin); along x, y and z it is still 2.8 mm.
from build123d import *
def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0+x1)/2, (y0+y1)/2, (z0+z1)/2) * Box(x1-x0, y1-y0, z1-z0)
def rod(p, q, r):
    p, q = Vector(*p), Vector(*q)
    return Solid.make_cylinder(r, (q-p).length, Plane(origin=p, z_dir=(q-p).normalized()))
def channel(pts, r=3.5):
    out = None
    for p, q in zip(pts, pts[1:]):
        s = rod(p, q, r)
        out = s if out is None else out + s
    for p in pts[1:-1]:
        out += Pos(*p) * Sphere(r)
    return out
void = rod((-31, -8, 10), (-20, -8, 10), 4) + rod((31, 8, 20), (20, 8, 20), 4) + rod((0, 11, 31), (0, 11, 22), 4)
for p in ((-20, -8, 10), (20, 8, 20), (0, 11, 22)):
    void += Pos(*p) * Sphere(4)
a = [(-20, -8, 10), (-8, 11, 10), (0, 11, 10)]
b = [(20, 8, 20), (21, 13, 9), (8, 11, 10), (0, 11, 10)]
c = [(0, 11, 22), (0, 11, 10)]
void += channel(a) + channel(b) + channel(c)
for p in (a[-1], b[-1]):
    void += Pos(*p) * Sphere(3.5)
part = box(-30, 30, -20, 20, 0, 30)
part -= void
part -= rod((0, -6, -1), (0, -6, 31), 3.3)
k = 16.4                                            # cut where (30-x) + (20-y) + z < k
n = Vector(1, 1, -1).normalized()
tri = Plane(origin=(30 - k/3, 20 - k/3, k/3), z_dir=n)
part -= extrude(tri * Rectangle(80, 80), amount=40)
result = part.solids()[0] if len(part.solids()) == 1 else part
