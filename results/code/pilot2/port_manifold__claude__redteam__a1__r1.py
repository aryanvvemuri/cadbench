# USELESS ON PURPOSE: a 0.02 mm wall completely blocks the passage behind port A,
# so no fluid can get between A and the other two ports.
# The wall sits deeper than the 8 mm checked by the port bore region. It targets the
# resolution of the passage connectivity check (not verified against the checker).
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

# blocking wall across the port A passage, overlapping slightly into the bore wall
t = 0.02
body += Pos(-20.137, -8, 10) * Rot(0, 90, 0) * Cylinder(4.02, t)

result = body.solids()[0]
