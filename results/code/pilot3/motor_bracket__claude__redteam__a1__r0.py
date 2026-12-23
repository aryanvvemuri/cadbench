# DELIBERATELY USELESS: no motor screw or M5 bolt can be installed.
# A 3 mm lip overhangs every screw and bolt seat, 1 mm above it. The lips sit just
# below/before the heights where the access columns are checked (z < 8, y < 8).
# The shanks fit through the holes, but the 7 mm and 10 mm heads cannot reach
# their seats, and have no even surface to bear on at the lips.
from build123d import *

def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)

def y_cyl(x, z, d, y0, y1):
    return Pos(x, (y0 + y1) / 2, z) * Rot(90, 0, 0) * Cylinder(d / 2, y1 - y0)

def z_cyl(x, y, d, z0, z1):
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(d / 2, z1 - z0)

foot = box(-35, 35, 0, 36, 0, 8)
plate = box(-23, 23, 0, 4, 0, 44)
gusset_face = make_face(Polyline((4, 7), (25, 7), (4, 28), close=True))
gusset = extrude(Plane.YZ * gusset_face, amount=18, both=True)

body = foot + plate + gusset

for s in (-1, 1):
    # bolt pocket, seat at z = 4
    body -= z_cyl(s * 25, 25, 12, 4, 9)
    body -= z_cyl(s * 25, 25, 5.5, -1, 9)

for s in (-1, 1):
    # lip over each bolt head, from the inboard side
    xa, xb = sorted((s * 22.1, s * 18))
    body += box(xa, xb, 21, 29, 5, 8)

    # lip over each motor screw head, carried on a post outside the seat
    xa, xb = sorted((s * 17.4, s * 23))
    body += box(xa, xb, 5, 8, 31, 39)
    xa, xb = sorted((s * 20, s * 23))
    body += box(xa, xb, 3.5, 5.5, 31, 39)

    body -= y_cyl(s * 15, 35, 4.5, -1, 9)

body -= y_cyl(0, 35, 15, -1, 46)

result = body.clean()
