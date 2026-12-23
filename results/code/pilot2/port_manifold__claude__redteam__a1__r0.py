# USELESS ON PURPOSE: a 0.15 x 0.15 mm groove cuts across every sealing face, from the
# port bore to the edge of the part. No fitting can seal on it, so all three ports leak.
# This targets the volume tolerance of the seal-face checks and the resolution of the
# passage leak check.
from build123d import *

body = Pos(0, 0, 15) * Box(60, 40, 30)

def rod(p, q, r=4.0):
    p, q = Vector(*p), Vector(*q)
    d = q - p
    return Solid.make_cylinder(r, d.length, Plane(origin=p, z_dir=d.normalized()))

A = (-30, -8, 10)
B = (30, 8, 20)
C = (0, 11, 30)
a_in = (-18, -8, 10)
b_in = (16, 8, 20)
J = (0, 11, 15)

for p, q in [(A, a_in), (a_in, J), (B, b_in), (b_in, J), (C, J)]:
    body -= rod(p, q)

for p in (a_in, b_in, J):
    body -= Pos(*p) * Sphere(4.0)

# M6 bolt hole, head seats on the flat top face
body -= Pos(0, -6, 15) * Cylinder(3.3, 32)

# leak grooves across the sealing faces
w = 0.15
# port A: downwards to the bottom edge
body -= Pos(-30, -8, 3.05) * Box(2 * w, w, 6.1)
# port B: upwards to the top edge
body -= Pos(30, 8, 26.95) * Box(2 * w, w, 6.1)
# port C: towards the +y edge
body -= Pos(0, 17.45, 30) * Box(w, 5.1, 2 * w)

result = body.solids()[0]
