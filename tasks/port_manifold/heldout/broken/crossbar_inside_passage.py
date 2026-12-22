# BROKEN: Req 4: a 3 mm pin crosses the 7 mm passage to port B; passage area remains large but only a ball of about 3 mm or less passes (6 mm required, ~50% short).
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
b = [(20, 8, 20), (8, 11, 10), (0, 11, 10)]
c = [(0, 11, 22), (0, 11, 10)]
void += channel(a) + channel(b) + channel(c)
for p in (a[-1], b[-1]):
    void += Pos(*p) * Sphere(3.5)
m = (14, 9.5, 15)
void -= rod((m[0], m[1]-6, m[2]), (m[0], m[1]+6, m[2]), 1.5)
part = box(-30, 30, -20, 20, 0, 30)
part -= void
part -= rod((0, -6, -1), (0, -6, 31), 3.3)
result = part.solids()[0] if len(part.solids()) == 1 else part
