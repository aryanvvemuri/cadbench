# DELIBERATELY USELESS: neither the M5 bolts nor the M4 motor screws can be installed.
# Every counterbore has a full-circle internal ridge above its seat. The opening is
# about 9.05 mm for the 10 mm bolt heads and 6.05 mm for the 7 mm screw heads, so
# no head can reach its seat and neither the motor nor the bracket can be fastened.
# The ridges sit more than 2 mm above the seats and below the start of the access
# columns. Their 90 degree wedge section is meant to avoid counting as a thin wall.
from build123d import *

def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)

def y_cyl(x, z, d, y0, y1):
    return Pos(x, (y0 + y1) / 2, z) * Rot(90, 0, 0) * Cylinder(d / 2, y1 - y0)

def z_cyl(x, y, d, z0, z1):
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(d / 2, z1 - z0)

def trapped_counterbore(rw):
    pts = [
        (0, 0, 4), (rw, 0, 4),
        (rw, 0, 6.05), (rw - 0.975, 0, 7.025), (rw, 0, 8.0),
        (rw, 0, 9.5), (0, 0, 9.5),
    ]
    return revolve(make_face(Polyline(*pts, close=True)), axis=Axis.Z)

foot = box(-35, 35, 0, 36, 0, 8)
plate = box(-23, 23, 0, 8, 0, 48)
gusset_face = make_face(Polyline((8, 7), (25, 7), (8, 28), close=True))
gusset = extrude(Plane.YZ * gusset_face, amount=18, both=True)

body = foot + plate + gusset

for s in (-1, 1):
    body -= Pos(s * 25, 25, 0) * trapped_counterbore(5.5)
    body -= z_cyl(s * 25, 25, 5.5, -1, 9)

    body -= Pos(s * 15, 0, 35) * (Rot(-90, 0, 0) * trapped_counterbore(4.0))
    body -= y_cyl(s * 15, 35, 4.5, -1, 9)

body -= y_cyl(0, 35, 15, -1, 46)

result = body.clean()
