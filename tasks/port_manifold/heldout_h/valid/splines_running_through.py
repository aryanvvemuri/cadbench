# Right: two swept spline pipes run into and through each other almost parallel.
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

def pipe(path, r):
    return sweep(Plane(origin=path @ 0, z_dir=path % 0) * Circle(r), path=path).solids()[0]

# two spline pipes arriving from opposite sides and running through each other, axes about 1.6 mm apart
pa = Spline((-19, -8, 10), (-9, 6, 13), (6, 9.6, 13.6), tangents=((1, 0, 0), (1, 0.05, 0)))
pb = Spline((19, 8, 20), (8, 11, 14.5), (-6, 11, 13), tangents=((-1, 0, 0), (-1, -0.05, 0)))
cuts = [ball((-19, -8, 10), 4.15), pipe(pa, 3.6), ball((19, 8, 20), 4.15), pipe(pb, 3.6),
        cyl((0, 11, 30), (0, 11, 12.5), 4),
        cyl((0, -6, -1), (0, -6, 31), 3.3), cyl((0, -6, 20), (0, -6, 31), 5.8)]
for c in PORTS + cuts:
    body -= c
result = body.solids()[0] if len(body.solids()) == 1 else body
