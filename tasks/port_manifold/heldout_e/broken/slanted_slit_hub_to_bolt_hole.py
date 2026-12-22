# Wrong: a 0.06 x 1.2 mm slanted flat slit leaks from the central hub into the bolt hole.
from build123d import *

def cyl(p0, p1, r):
    p0, p1 = Vector(*p0), Vector(*p1)
    d = p1 - p0
    return Solid.make_cylinder(r, d.length, Plane(origin=p0, z_dir=d.normalized()))

def ball(p, r):
    return Solid.make_sphere(r).moved(Location(p))

def box(x0, x1, y0, y1, z0, z1):
    return Solid.make_box(x1 - x0, y1 - y0, z1 - z0).moved(Location((x0, y0, z0)))

body = box(-30, 30, -19.8, 19.8, 0, 30)
body = chamfer(body.edges().filter_by(Axis.Z), 3)
body = chamfer(body.faces().sort_by(Axis.Z)[-1].edges() + body.faces().sort_by(Axis.Z)[0].edges(), 1)
H = (0, 11, 13)

def sweep_circle(path, r):
    return sweep(Plane(origin=path @ 0, z_dir=path % 0) * Circle(r), path=path)

c45 = 0.7071067811865476
bend_a = ThreePointArc((-22, -8, 10), (-22 + 10 * c45, 2 - 10 * c45, 10), (-12, 2, 10))
bend_b = ThreePointArc((22, 8, 20), (22 - 7 * c45, 8, 13 + 7 * c45), (15, 8, 13))
cuts = [cyl((-30, -8, 10), (-22, -8, 10), 4), ball((-22, -8, 10), 3.7),
        sweep_circle(bend_a, 3.7), ball((-12, 2, 10), 3.7),
        cyl((-12, 2, 10), H, 3.6),
        cyl((30, 8, 20), (22, 8, 20), 4), ball((22, 8, 20), 3.7),
        sweep_circle(bend_b, 3.7), ball((15, 8, 13), 3.7),
        cyl((15, 8, 13), H, 3.6),
        cyl((0, 11, 30), H, 4), ball(H, 5.5),
        cyl((0, -6, -1), (0, -6, 31), 3.3), cyl((0, -6, 20), (0, -6, 31), 6),
        box(-10, 10, 6, 16, -1, 2)]
for x in (-18, -10.8, 10.8, 18):
    for z in (9, 16.2, 23.4):
        cuts.append(cyl((x, -21, z), (x, -15.8, z), 2))
for x in (-19, -11.8, 11.8, 19):
    cuts.append(cyl((x, 21, 5.5), (x, 16.8, 5.5), 2))
for x in (-18, 18):
    cuts.append(cyl((x, -8.5, 31), (x, -8.5, 22), 4))
for c in cuts:
    body -= c
a, b = Vector(-2.5, 9, 11.5), Vector(0, -6, 15.5)
d = (b - a).normalized()
pl = Plane(origin=a, x_dir=d.cross(Vector(0, 0, 1)).normalized(), z_dir=d)
body -= extrude(pl * Rectangle(1.2, 0.06), amount=(b - a).length).solids()[0]
result = body.solids()[0] if len(body.solids()) == 1 else body
