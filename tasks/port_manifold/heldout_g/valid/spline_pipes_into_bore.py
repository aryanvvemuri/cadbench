# Right: passages swept along free 3D splines that end inside the port C bore.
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

def pipe(path, r):
    return sweep(Plane(origin=path @ 0, z_dir=path % 0) * Circle(r), path=path).solids()[0]

# free 3D splines that end inside the vertical port C bore, so no sphere patches are needed
pa = Spline((-20, -8, 10), (-13, 0, 14), (-7, 9, 12), (0, 11, 13), tangents=((1, 0, 0), (1, 0, 0)))
pb = Spline((20, 8, 20), (10, 9.5, 17), (0, 11, 16), tangents=((-1, 0, 0), (-1, 0, 0)))
cuts = [cyl((-30, -8, 10), (-20, -8, 10), 4), pipe(pa, 3.6),
        cyl((30, 8, 20), (20, 8, 20), 4), pipe(pb, 3.6),
        cyl((0, 11, 30), (0, 11, 8.5), 4.1),
        cyl((0, -6, -1), (0, -6, 31), 3.3), cyl((0, -6, 20), (0, -6, 31), 5.8)]
for c in cuts:
    body -= c
result = body.solids()[0] if len(body.solids()) == 1 else body
