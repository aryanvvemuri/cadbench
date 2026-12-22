# Right: smaller pipes enter a larger bore off-centre, grazing its wall.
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
# smaller pipes enter a larger central bore off-centre, grazing its wall
cuts = [cyl((0, 11, 30), (0, 11, 22), 4), cyl((0, 11, 22.01), (0, 11, 8), 4.8),
        ball((-19, -8, 10), 4.15), cyl((-19, -8, 10), (-12, 12.3, 12), 3.4), ball((-12, 12.3, 12), 3.4),
        cyl((-12, 12.3, 12), (0, 12.3, 12), 3.4),
        ball((19, 8, 20), 4.15), cyl((19, 8.5, 19.7), (12, 9.8, 18), 3.4), ball((12, 9.8, 18), 3.4),
        cyl((12, 9.8, 18), (0, 9.8, 18), 3.4),
        cyl((0, -6, -1), (0, -6, 31), 3.3), cyl((0, -6, 20), (0, -6, 31), 5.8)]
for c in PORTS + cuts:
    body -= c
result = body.solids()[0] if len(body.solids()) == 1 else body
