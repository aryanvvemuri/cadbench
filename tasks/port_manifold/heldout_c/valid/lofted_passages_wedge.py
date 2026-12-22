"""Sloped-front body with passages lofted from round to oval and back."""
from build123d import *


def rod(a, b, r):
    a, b = Vector(*a), Vector(*b)
    d = b - a
    return Solid.make_cylinder(r, d.length, Plane(origin=a, z_dir=d.normalized()))


# side profile: full height at the back, sloping down towards the front (-y)
prof = [(-20, 0), (20, 0), (20, 30), (2, 30), (-20, 22)]
body = extrude(make_face(Polyline(*[(-30, y, z) for y, z in prof], close=True)), amount=60, dir=(1, 0, 0))
top = body.edges().filter_by(Axis.X).sort_by(Axis.Z)[-3:]
body = fillet(top.filter_by(lambda e: e.center().Y < 10), 2.0)   # keep port C's face sharp at the back

HUB = (0, 10, 15.5)
fluid = Pos(*HUB) * Sphere(5.0)


def branch(port, direction, mid, depth=10.0):
    p, d = Vector(*port), Vector(*direction)
    end = p + d * depth
    out = rod(p, end, 4.0) + Pos(*end) * Sphere(4.0)
    m, h = Vector(*mid), Vector(*HUB)
    u = (h - end).normalized()
    s0 = Plane(origin=end, z_dir=u) * Circle(3.6)
    s1 = Plane(origin=m, z_dir=u) * Circle(3.3)
    s2 = Plane(origin=h, z_dir=u) * Circle(3.6)
    return out + loft([s0.face(), s1.face(), s2.face()], ruled=True)


fluid += branch((-30, -8, 10), (1, 0, 0), (-9, 3, 12.5), 12.0)
fluid += branch((30, 8, 20), (-1, 0, 0), (9, 9, 17.5), 12.0)
fluid += branch((0, 11, 30), (0, 0, -1), (0, 10.5, 18.5), 9.0)
body -= fluid

body -= Pos(0, -6, 15) * Cylinder(3.3, 40)
body -= Pos(0, -6, 9) * Cylinder(5.8, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

result = body.solids()[0]
