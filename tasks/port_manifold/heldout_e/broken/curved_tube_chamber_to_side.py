# Wrong: a 0.4 mm diameter curved capillary leaks from the chamber out through the back side face (y = +19.8).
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
chamber = box(-21.5, 21.5, -16, 16.5, 4, 21.5)
chamber = fillet(chamber.edges().filter_by(Axis.Z), 3)
chamber += box(12, 21.5, 2, 14, 15, 25)
boss = cyl((0, -6, 3), (0, -6, 23), 9) + box(-9, 9, -17, -6, 3, 23)
chamber -= boss
body -= chamber
body -= cyl((-30, -8, 10), (-21, -8, 10), 4)
body -= cyl((30, 8, 20), (21, 8, 20), 4)
body -= cyl((0, 11, 30), (0, 11, 21), 4)
body -= cyl((0, -6, -1), (0, -6, 31), 3.3)
body -= cyl((0, -6, 16), (0, -6, 31), 5.8)
arc = ThreePointArc((-14, 16, 9), (-11.5, 18.6, 10.5), (-7, 20.6, 15))
body -= sweep(Plane(origin=arc @ 0, z_dir=arc % 0) * Circle(0.2), path=arc, is_frenet=False)
result = body.solids()[0] if len(body.solids()) == 1 else body
