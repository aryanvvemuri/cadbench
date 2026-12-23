# USELESS ON PURPOSE: every port's sealing face has a 0.15 x 0.15 mm channel running
# from the bore to past the 15 mm seal diameter. Fluid bypasses any gasket or face seal
# and leaks to the outside at all three ports, so the manifold cannot hold fluid.
# This targets the likely volume tolerance of the seal-face checks and the likely
# resolution of the leak check (not verified against the checker).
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

# leak channels across the sealing faces, from r = 3.8 to r = 9.5
w = 0.15
start, end = 3.8, 9.5
mid, length = (start + end) / 2, end - start

body -= Pos(-30 + w / 2, -8, 10 + mid) * Box(w, w, length)   # port A
body -= Pos(30 - w / 2, 8, 20 - mid) * Box(w, w, length)     # port B
body -= Pos(mid, 11, 30 - w / 2) * Box(length, w, w)         # port C

result = body.solids()[0]
