# Wrong: port C's bore meets the rest only through a lens-shaped window 5.0 mm wide.
from build123d import *

def cyl(p0, p1, r):
    p0, p1 = Vector(*p0), Vector(*p1)
    d = p1 - p0
    return Solid.make_cylinder(r, d.length, Plane(origin=p0, z_dir=d.normalized()))

def ball(p, r):
    return Solid.make_sphere(r, Plane(origin=p, z_dir=(1, 1, 1)))

def box(x0, x1, y0, y1, z0, z1):
    return Solid.make_box(x1 - x0, y1 - y0, z1 - z0).moved(Location((x0, y0, z0)))

body = box(-30, 30, -19.8, 19.8, 0, 30)
body = chamfer(body.edges().filter_by(Axis.Z), 3)
PORTS = [cyl((-30, -8, 10), (-19, -8, 10), 4), cyl((30, 8, 20), (19, 8, 20), 4)]
# port C bore and a second bore side by side, overlapping only in a 5.0 mm wide lens
d = 2 * (16 - 2.5 ** 2) ** 0.5
cuts = [cyl((0, 11, 30), (0, 11, 13), 4), cyl((-d, 11, 20), (-d, 11, 8), 4),
        ball((-19, -8, 10), 4.15), cyl((-19, -8, 10), (-7.5, 11, 9.5), 3.6), ball((-7.5, 11, 9.5), 3.6),
        ball((19, 8, 20), 4.15), cyl((19, 8, 20), (2.5, 11, 18), 3.6), ball((2.5, 11, 18), 3.6),
        cyl((0, -6, -1), (0, -6, 31), 3.3), cyl((0, -6, 20), (0, -6, 31), 5.8)]
for c in PORTS + cuts:
    body -= c
result = body.solids()[0] if len(body.solids()) == 1 else body
