# Wrong: a 0.08 mm annular slit at z=6 (r 3.3 to 5.9) cuts right across the material under the bolt head.
from build123d import *

def cyl(p0, p1, r):
    p0, p1 = Vector(*p0), Vector(*p1)
    d = p1 - p0
    return Solid.make_cylinder(r, d.length, Plane(origin=p0, z_dir=d.normalized()))

def ball(p, r):
    return Solid.make_sphere(r).moved(Location(p))

def box(x0, x1, y0, y1, z0, z1):
    return Solid.make_box(x1 - x0, y1 - y0, z1 - z0).moved(Location((x0, y0, z0)))

pts = [(-30, -18), (-22, -19.5), (22, -19.5), (30, -16), (30, 17), (24, 19.5), (-24, 19.5), (-30, 16)]
body = extrude(make_face(Polyline(*pts, close=True)), amount=30)
body = body.solids()[0]
# sloped cuts: front top and left top
def prism_x(yz, x0, x1):
    f = make_face(Polyline(*[(x0, y, z) for y, z in yz], close=True))
    return extrude(f, amount=x1 - x0, dir=(1, 0, 0)).solids()[0]

def prism_y(xz, y0, y1):
    f = make_face(Polyline(*[(x, y0, z) for x, z in xz], close=True))
    return extrude(f, amount=y1 - y0, dir=(0, 1, 0)).solids()[0]

body -= prism_x([(-22, 19), (-11, 32), (-22, 32)], -32, 32)
body -= prism_y([(-32, 20), (-18, 32), (-32, 32)], -22, 22)
# open bolt bay with a low seat at z = 8
body -= cyl((0, -6, 8), (0, -6, 32), 7)
body -= box(-7, 7, -22, -6, 8, 32)
body -= cyl((0, -6, -1), (0, -6, 9), 3.3)
J = (0, 11, 13)
taper = loft([Plane(origin=(16, 9, 18), z_dir=Vector(-16, 2, -5).normalized()) * Circle(4),
              Plane(origin=J, z_dir=Vector(-16, 2, -5).normalized()) * Circle(3.4)])
cuts = [cyl((-30, -8, 10), (-20, -8, 10), 4), ball((-20, -8, 10), 4),
        cyl((-20, -8, 10), (-14, 2, 11), 3.5), ball((-14, 2, 11), 3.5),
        cyl((-14, 2, 11), J, 3.5),
        cyl((30, 8, 20), (20, 8, 20), 4), ball((20, 8, 20), 4),
        cyl((20, 8, 20), (16, 9, 18), 4), ball((16, 9, 18), 4),
        taper.solids()[0],
        cyl((0, 11, 30), J, 4), ball(J, 4.5)]
for c in cuts:
    body -= c
body -= cyl((0, -6, 5.96), (0, -6, 6.04), 5.9) - cyl((0, -6, 5), (0, -6, 7), 3.0)
result = body.solids()[0] if len(body.solids()) == 1 else body
