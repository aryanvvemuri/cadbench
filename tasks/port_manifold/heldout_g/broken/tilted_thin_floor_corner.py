# Wrong: a chamfered chamber corner and a tilted outside pocket leave a 1.5 mm wall slanted to all three axes.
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
chamber = box(-21.5, 21.5, -16, 16.5, 4, 21.5)
chamber += box(12, 21.5, 2, 14, 15, 25)
boss = cyl((0, -6, 3), (0, -6, 23), 9) + box(-9, 9, -17, -6, 3, 23)
chamber -= boss
corner = Vector(-21.5, 16.5, 21.5)
a, b, c = corner + (11, 0, 0), corner + (0, -11, 0), corner + (0, 0, -11)
faces = [Face(Wire.make_polygon(t, close=True)) for t in ((corner, a, b), (corner, b, c), (corner, c, a), (a, c, b))]
chamber -= Solid(Shell(faces))
body -= chamber
body -= cyl((-30, -8, 10), (-21, -8, 10), 4)
body -= cyl((30, 8, 20), (21, 8, 20), 4)
body -= cyl((0, 11, 30), (0, 11, 21), 4)
body -= cyl((0, -6, -1), (0, -6, 31), 3.3)
body -= cyl((0, -6, 16), (0, -6, 31), 5.8)
n = Vector(-1, 1, 1).normalized()
floor = corner + (11 / 3, -11 / 3, -11 / 3) + n * 1.5
body -= Solid.make_cylinder(6, 30, Plane(origin=floor, z_dir=n))
result = body.solids()[0] if len(body.solids()) == 1 else body
