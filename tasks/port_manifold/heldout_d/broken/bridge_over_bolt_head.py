# Wrong: a bridge from the port C boss overhangs the bolt seat, blocking 2.5 mm of the 11 mm head/driver column.
from build123d import *

def cyl(p0, p1, r):
    p0, p1 = Vector(*p0), Vector(*p1)
    d = p1 - p0
    return Solid.make_cylinder(r, d.length, Plane(origin=p0, z_dir=d.normalized()))

def ball(p, r):
    return Solid.make_sphere(r).moved(Location(p))

def box(x0, x1, y0, y1, z0, z1):
    return Solid.make_box(x1 - x0, y1 - y0, z1 - z0).moved(Location((x0, y0, z0)))

J = Vector(0, 9, 13)
paths = [
    Spline((-22, -8, 10), (-10, 1, 11.5), J, tangents=((1, 0, 0), (1, 0.3, 0.1))),
    Spline((22, 8, 20), (10, 9, 15), J, tangents=((-1, 0, 0), (-1, 0, 0))),
    Spline((0, 11, 22), J, tangents=((0, 0, -1), (0, -0.3, -1))),
]

def tube(path, r):
    return sweep(Plane(origin=path @ 0, z_dir=path % 0) * Circle(r), path=path)

body = box(-30, 30, -19.5, 19.5, 0, 7)
body += cyl((-30, -8, 10), (-21.5, -8, 10), 8)
body += cyl((30, 8, 20), (21.5, 8, 20), 8)
body += box(21.5, 30, 2, 14, 0, 18)
body += cyl((0, 11, 30), (0, 11, 17), 8)
body += cyl((0, -6, 0), (0, -6, 19), 8)
for p in paths:
    body += tube(p, 6.8)
# solid keels under the tubes, so there are no crevices above the plate
keel_a = make_face(Polyline((-23, -13, 0), (-10, 0, 0), (1, 5, 0), (1, 14, 0), (-7, 13, 0), (-23, -3, 0), close=True))
body += extrude(keel_a, amount=9, dir=(0, 0, 1)).solids()[0]
side_b = [((paths[1] @ (i / 10)).X, (paths[1] @ (i / 10)).Z) for i in range(11)]
keel_b = make_face(Polyline(*[(x, 3, z) for x, z in side_b], (0, 3, 0), (side_b[0][0], 3, 0), close=True))
body += extrude(keel_b, amount=11, dir=(0, 1, 0)).solids()[0]
body += ball((J.X, J.Y, J.Z), 7.0)
body += box(-6, 6, -1, 8, 0, 19)  # web joining the bolt boss to the hub and port C boss, so no slit
body -= cyl((-30, -8, 10), (-22, -8, 10), 4)
body -= cyl((30, 8, 20), (22, 8, 20), 4)
body -= cyl((0, 11, 30), (0, 11, 22), 4)
for p, start in zip(paths, [(-22, -8, 10), (22, 8, 20), (0, 11, 22)]):
    body -= ball(start, 3.7)
    body -= tube(p, 3.7)
body -= ball((J.X, J.Y, J.Z), 4.2)
body -= cyl((0, -6, -1), (0, -6, 31), 3.3)
body += box(-4, 4, -3, 6, 25, 29)
result = body.solids()[0] if len(body.solids()) == 1 else body
