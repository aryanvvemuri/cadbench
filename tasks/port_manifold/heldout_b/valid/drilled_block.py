"""Machinist style: rectangular block, straight drillings, ball-ended where they meet."""
from build123d import *

R = 4.0


def bore(a, b, r=R):
    a, b = Vector(*a), Vector(*b)
    d = b - a
    return Solid.make_cylinder(r, d.length, Plane(origin=a, z_dir=d.normalized()))


def ball(p, r=R):
    return Pos(*p) * Sphere(r)


body = Pos(0, 0, 0) * Box(60, 40, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))
body = chamfer(body.edges().filter_by(Axis.Z), 2.0)

a0, a1 = (-30, -8, 10), (-16, -8, 10)
a2 = (-16, 11, 10)
j = (0, 11, 12)
b0, b1 = (30, 8, 20), (15, 8, 20)

body -= bore(a0, a1)
body -= ball(a1)
body -= bore(a1, a2)
body -= ball(a2)
body -= bore(a2, j)
body -= ball(j, 4.6)
body -= bore((0, 11, 30), j)
body -= bore(b0, b1)
body -= ball(b1)
body -= bore(b1, j)

# bolt: through hole with a deep counterbore
body -= Pos(0, -6, 15) * Cylinder(3.3, 40)
body -= Pos(0, -6, 14) * Cylinder(5.8, 20, align=(Align.CENTER, Align.CENTER, Align.MIN))

result = body.solids()[0]
