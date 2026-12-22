# Right: drilled legs inside a body with rippled spline side walls and a wavy top.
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

import math
# rippled front and back walls (spline outline), flat around the port C face
def ripple(x, sign):
    base, amp = 18.8, 0.8
    if sign > 0 and abs(x) <= 10:
        return 19.6
    return base + amp * math.cos((abs(x) - 10) * 2 * math.pi / 10)

front = [(x, -ripple(x, -1), 0) for x in [-30 + 2.5 * i for i in range(25)]]
back_r = [(x, ripple(x, 1), 0) for x in [30 - 2.5 * i for i in range(9)]]      # x 30 .. 10
back_l = [(x, ripple(x, 1), 0) for x in [-10 - 2.5 * i for i in range(9)]]     # x -10 .. -30
x_edge = [(1, 0, 0), (1, 0, 0)]
outline = Wire([Spline(*front), Line(front[-1], back_r[0]), Spline(*back_r), Line(back_r[-1], back_l[0]),
                Spline(*back_l), Line(back_l[-1], front[0])])
body = body & extrude(Face(outline), amount=30, dir=(0, 0, 1))
# wavy top on both sides of the port C face
for s in (-1, 1):
    pts = [(s * (9 + 2.625 * i), -25, 30 - 1.6 * math.sin(math.pi * i / 4) ** 2) for i in range(9)]
    wave = Spline(*pts)
    cap = Wire([wave, Line(wave @ 1, (pts[-1][0], -25, 34)), Line((pts[-1][0], -25, 34), (pts[0][0], -25, 34)),
                Line((pts[0][0], -25, 34), wave @ 0)])
    body -= extrude(Face(cap), amount=50, dir=(0, 1, 0))
body = body.solids()[0]
result = body.solids()[0] if len(body.solids()) == 1 else body
