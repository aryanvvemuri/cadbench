# Wrong: the back face is 15 degrees out of parallel with the chamber wall; the wall tapers to about 1.1 mm (under 2.0 mm over about 60 mm2).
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
import math
k = math.tan(math.radians(15))
y_at = lambda x: 17.6 + k * (x + 18.5)  # outside face; the chamber wall is at y = 16.5
x1 = -18.5 + (19.8 - 17.6) / k
tri = make_face(Polyline((-31, y_at(-31), -1), (x1, 19.8, -1), (x1 + 1, 19.8 + k, -1), (x1 + 1, 25, -1), (-31, 25, -1), close=True))
body -= extrude(tri, amount=32, dir=(0, 0, 1)).solids()[0]
result = body.solids()[0] if len(body.solids()) == 1 else body
