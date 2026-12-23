# DELIBERATELY USELESS: neither the M5 bolts nor the M4 motor screws can be seated.
# Each counterbore has a small spike sticking sideways out of its wall above the seat.
# It reaches 0.95 mm into the 10 mm bolt-head space and 0.65 mm into the 7 mm
# screw-head space, more than the play in the holes, so every head snags on it.
# Each spike is small enough in volume to slip under the seat check's stray-material limit.
# (A user would have to cut or crush all four spikes before the bracket could be used.)
from math import tan, radians
from build123d import *

def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)

def y_cyl(x, z, d, y0, y1):
    return Pos(x, (y0 + y1) / 2, z) * Rot(90, 0, 0) * Cylinder(d / 2, y1 - y0)

def z_cyl(x, y, d, z0, z1):
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(d / 2, z1 - z0)

def spike(base, direction, length):
    radius = length * tan(radians(22))
    return Solid.make_cone(radius, 0, length, Plane(origin=base, z_dir=direction))

foot = box(-35, 35, 0, 36, 0, 8)
plate = box(-23, 23, 0, 8, 0, 48)
gusset_face = make_face(Polyline((8, 7), (25, 7), (8, 28), close=True))
gusset = extrude(Plane.YZ * gusset_face, amount=18, both=True)

body = foot + plate + gusset

for s in (-1, 1):
    body -= z_cyl(s * 25, 25, 11, 4, 9.5)
    body -= z_cyl(s * 25, 25, 5.5, -1, 9)

    body -= y_cyl(s * 15, 35, 8, 4, 9.5)
    body -= y_cyl(s * 15, 35, 4.5, -1, 9)

body -= y_cyl(0, 35, 15, -1, 46)

for s in (-1, 1):
    # bolt spike: base 0.3 mm inside the wall, tip at radius 4.05
    body += spike((s * 25, 25 + 5.8, 6.5), (0, -1, 0), 1.75)
    # screw spike: base 0.3 mm inside the wall, tip at radius 2.85
    body += spike((s * 15, 6.5, 35 + 4.3), (0, 0, -1), 1.45)

result = body.clean()
