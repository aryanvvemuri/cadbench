# Right: passages swept along free 3D splines with changing circular cross-section.
from build123d import *

def cyl(p0, p1, r):
    p0, p1 = Vector(*p0), Vector(*p1)
    d = p1 - p0
    return Solid.make_cylinder(r, d.length, Plane(origin=p0, z_dir=d.normalized()))

def ball(p, r):
    return Solid.make_sphere(r, Plane(origin=p, z_dir=(1, 1, 1)))

def box(x0, x1, y0, y1, z0, z1):
    return Solid.make_box(x1 - x0, y1 - y0, z1 - z0).moved(Location((x0, y0, z0)))

import math
body = box(-30, 30, -19.8, 19.8, 0, 30)
body = fillet(body.edges().filter_by(Axis.Z), 4)
J = (0, 10, 14)

def horn(path, r0, r1):
    # sweep along the spline, circular section changing from r0 to r1
    secs = [Plane(origin=path @ t, z_dir=path % t) * Circle(r) for t, r in ((0, r0), (1, r1))]
    return sweep(secs, path=path, multisection=True).solids()[0]

# two free 3D splines per branch, the section narrowing then widening
ma, mb = Vector(-11.5, -1, 13), Vector(11, 6, 15)
pa = Spline((-20, -8, 10), ma, tangents=((1, 0, 0), (0.6, 0.75, 0.15)))
pa2 = Spline(ma, J, tangents=((0.6, 0.75, 0.15), (1, 0.6, -0.1)))
pb = Spline((20, 8, 20), mb, tangents=((-1, 0, 0), (-0.7, 0.3, -0.65)))
pb2 = Spline(mb, J, tangents=((-0.7, 0.3, -0.65), (-1, 0.4, 0)))
cuts = [ball(J, 4.8),
        cyl((-30, -8, 10), (-22, -8, 10), 4), cyl((30, 8, 20), (22, 8, 20), 4), cyl((0, 11, 30), (0, 11, 22), 4),
        cyl((-22, -8, 10), (-20, -8, 10), 4), ball((-20, -8, 10), 4.15), horn(pa, 4.0, 3.5), ball(tuple(ma), 3.55), horn(pa2, 3.5, 4.3),
        cyl((22, 8, 20), (20, 8, 20), 4), ball((20, 8, 20), 4.15), horn(pb, 4.0, 4.4), ball(tuple(mb), 4.45), horn(pb2, 4.4, 3.5),
        cyl((0, 11, 22), (0, 11, 20.5), 4), ball((0, 11, 20.5), 4.15), cyl((0, 11, 20.5), (0, 10, 14), 3.7),
        cyl((0, -6, -1), (0, -6, 31), 3.3), cyl((0, -6, 20), (0, -6, 31), 5.8)]
for c in cuts:
    body -= c
result = body.solids()[0] if len(body.solids()) == 1 else body
