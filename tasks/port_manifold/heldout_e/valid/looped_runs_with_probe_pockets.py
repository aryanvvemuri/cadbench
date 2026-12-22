# Right: two parallel looped runs 2.8 mm apart, with fine blind holes and narrow slots stopping 2.8 mm short of them; no leak.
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
top, low = 18, 8.2  # two parallel runs, r 3.5, with a 2.8 mm web between them
cuts = [
    # ports
    cyl((-30, -8, 10), (-22, -8, 10), 4), cyl((30, 8, 20), (22, 8, 20), 4), cyl((0, 11, 30), (0, 11, 22), 4),
    # loop: B -> upper run -> drop -> lower run -> riser back to B
    ball((22, 8, 20), 4), cyl((22, 8, 20), (18, 8, top), 3.5),
    cyl((18, 8, top), (-16, 8, top), 3.5), ball((18, 8, top), 3.5), ball((-16, 8, top), 3.5),
    cyl((-16, 8, top), (-16, 8, low), 3.5), ball((-16, 8, low), 3.5),
    cyl((-16, 8, low), (18, 8, low), 3.5), ball((18, 8, low), 3.5), cyl((18, 8, low), (18, 8, top), 3.5),
    # C into the upper run, A into the foot of the drop
    ball((0, 11, 22), 4), cyl((0, 11, 22), (0, 9, 18), 3.5), ball((0, 9, 18), 3.5),
    cyl((-22, -8, 10), (-18, -8, 10), 4), ball((-18, -8, 10), 4), cyl((-18, -8, 10), (-16, 8, low), 3.5),
    # bolt
    cyl((0, -6, -1), (0, -6, 31), 3.3), cyl((0, -6, 24), (0, -6, 31), 5.8),
    # outside pockets aimed at the passages, all stopping 2.8 mm or more short
    box(-10, 12, 7.35, 8.65, -1, 1.9),
    box(-11, -6, 12.7, 21, 12.45, 13.75), box(6, 12, 12.7, 21, 12.45, 13.75),
]
for x in (-8, 8):
    for z in (low, top):
        cuts.append(cyl((x, -21, z), (x, 1.7, z), 0.6))
for x in (-10, 10):
    cuts.append(cyl((x, 8, 31), (x, 8, 24.3), 0.6))
for c in cuts:
    body -= c
result = body.solids()[0] if len(body.solids()) == 1 else body
