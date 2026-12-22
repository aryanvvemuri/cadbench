# Right: lofted waisted body with a curved chamber swept along a spline.
from build123d import *

def cyl(p0, p1, r):
    p0, p1 = Vector(*p0), Vector(*p1)
    d = p1 - p0
    return Solid.make_cylinder(r, d.length, Plane(origin=p0, z_dir=d.normalized()))

def ball(p, r):
    return Solid.make_sphere(r).moved(Location(p))

def box(x0, x1, y0, y1, z0, z1):
    return Solid.make_box(x1 - x0, y1 - y0, z1 - z0).moved(Location((x0, y0, z0)))

def section(x, w):
    rb, rt = 4, 1
    c = 0.7071067811865476
    P = lambda y, z: (x, y, z)
    return Wire([
        Line(P(-w + rb, 0), P(w - rb, 0)),
        ThreePointArc(P(w - rb, 0), P(w - rb + rb * c, rb - rb * c), P(w, rb)),
        Line(P(w, rb), P(w, 30 - rt)),
        ThreePointArc(P(w, 30 - rt), P(w - rt + rt * c, 30 - rt + rt * c), P(w - rt, 30)),
        Line(P(w - rt, 30), P(-w + rt, 30)),
        ThreePointArc(P(-w + rt, 30), P(-w + rt - rt * c, 30 - rt + rt * c), P(-w, 30 - rt)),
        Line(P(-w, 30 - rt), P(-w, rb)),
        ThreePointArc(P(-w, rb), P(-w + rb - rb * c, rb - rb * c), P(-w + rb, 0)),
    ])

# blended body: sections of varying width lofted along x (waisted near the ports, full in the middle)
widths = [(-30, 18.5), (-20, 17.0), (-9, 19.7), (0, 19.7), (9, 19.7), (20, 17.0), (30, 18.5)]
body = loft([Face(section(x, w)) for x, w in widths]).solids()[0]

# curved (banana) chamber swept along a spline
spine = Spline((-15, 3, 12), (-6, 9.2, 12.5), (6, 9.7, 14), (15, 7, 17))
chamber = sweep(Plane(origin=spine @ 0, z_dir=spine % 0) * Circle(6.3), path=spine)
cuts = [chamber.solids()[0], ball((-15, 3, 12), 6.3), ball((15, 7, 17), 6.3),
        cyl((-30, -8, 10), (-22, -8, 10), 4), cyl((-22, -8, 10), (-19, -8, 10), 4), ball((-19, -8, 10), 4), cyl((-19, -8, 10), (-15, 3, 12), 3.6),
        cyl((30, 8, 20), (22, 8, 20), 4), cyl((22, 8, 20), (19, 8, 20), 4), ball((19, 8, 20), 4), cyl((19, 8, 20), (15, 7, 17), 3.6),
        cyl((0, 11, 30), (0, 11, 22), 4), ball((0, 11, 22), 4), cyl((0, 11, 22), (0, 10, 14), 3.8),
        cyl((0, -6, -1), (0, -6, 31), 3.3), cyl((0, -6, 22), (0, -6, 31), 5.8)]
for c in cuts:
    body -= c
result = body.solids()[0] if len(body.solids()) == 1 else body
