# Right: slanted long faces and a dovetail groove give sharp edges of about 59 to 84 degrees; walls are thick.
from build123d import *

def cyl(p0, p1, r):
    p0, p1 = Vector(*p0), Vector(*p1)
    d = p1 - p0
    return Solid.make_cylinder(r, d.length, Plane(origin=p0, z_dir=d.normalized()))

def ball(p, r):
    return Solid.make_sphere(r, Plane(origin=p, z_dir=(1, 1, 1)))

def box(x0, x1, y0, y1, z0, z1):
    return Solid.make_box(x1 - x0, y1 - y0, z1 - z0).moved(Location((x0, y0, z0)))

def prism(pts, vec):
    return extrude(make_face(Polyline(*pts, close=True)), amount=Vector(*vec).length, dir=Vector(*vec).normalized()).solids()[0]

def dovetail(y0, y1, under, depth):
    # groove in the bottom face, wider inside than at the mouth: sharp mouth edges
    return prism([(-31, y0, 0), (-31, y1, 0), (-31, y1 + under, depth), (-31, y0 - under, depth)], (62, 0, 0)) + \
        prism([(-31, y0, -1), (-31, y1, -1), (-31, y1, 0), (-31, y0, 0)], (62, 0, 0))
# front leans in, back leans out (undercut), dovetail groove under the junction
body = prism([(-30, -19.8, 0), (-30, 16.5, 0), (-30, 19.8, 30), (-30, -16, 30)], (60, 0, 0))
body -= dovetail(6, 11, 2.2, 3.5)
J = (0, 10, 13)
cuts = [cyl((-30, -8, 10), (-16, -8, 10), 4), ball((-16, -8, 10), 4.15),
        cyl((-16, -8, 10), (-14, 6, 12), 3.6), ball((-14, 6, 12), 3.7),
        cyl((-14, 6, 12), J, 3.6),
        cyl((30, 8, 20), (16, 8, 20), 4), ball((16, 8, 20), 4.15),
        cyl((16, 8, 20), J, 3.6),
        cyl((0, 11, 30), (0, 11, 16), 4), ball((0, 11, 16), 4.15),
        cyl((0, 11, 16), J, 3.6), ball(J, 4.4),
        cyl((0, -6, -1), (0, -6, 31), 3.3), cyl((0, -6, 14), (0, -6, 31), 5.8)]
for c in cuts:
    body -= c
result = body.solids()[0] if len(body.solids()) == 1 else body
