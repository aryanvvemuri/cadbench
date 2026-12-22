# Wrong: a sharp knife-edge ring below port C narrows the passage to 5.0 mm (harm limit 5.5).
from build123d import *

def cyl(p0, p1, r):
    p0, p1 = Vector(*p0), Vector(*p1)
    d = p1 - p0
    return Solid.make_cylinder(r, d.length, Plane(origin=p0, z_dir=d.normalized()))

def ball(p, r):
    return Solid.make_sphere(r).moved(Location(p))

def box(x0, x1, y0, y1, z0, z1):
    return Solid.make_box(x1 - x0, y1 - y0, z1 - z0).moved(Location((x0, y0, z0)))

body = box(-30, 30, -19.7, 19.7, 0, 30)
J = (0, 10, 13)
cuts = [cyl((-30, -8, 10), (-16, -8, 10), 4), ball((-16, -8, 10), 4),
        cyl((-16, -8, 10), (-14, 6, 12), 3.6), ball((-14, 6, 12), 3.6),
        cyl((-14, 6, 12), J, 3.6),
        cyl((30, 8, 20), (16, 8, 20), 4), ball((16, 8, 20), 4),
        cyl((16, 8, 20), J, 3.6),
        cyl((0, 11, 30), (0, 11, 16), 4), ball((0, 11, 16), 4),
        cyl((0, 11, 16), J, 3.6), ball(J, 4.2),
        cyl((0, -6, -1), (0, -6, 31), 3.3), cyl((0, -6, 14), (0, -6, 31), 5.8)]
for c in cuts:
    body = body - c
ring = revolve(make_face(Polyline((4.05, 0, 18.2), (2.5, 0, 18.5), (4.05, 0, 18.8), close=True)), axis=Axis.Z)
body += ring.solids()[0].moved(Location((0, 11, 0)))
result = body.solids()[0] if len(body.solids()) == 1 else body
