from build123d import *

def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)

# Foot and motor plate
foot = box(-35, 35, 0, 45, 0, 6)
plate = box(-23, 23, 0, 6, 0, 48)
body = foot + plate

# Two triangular gussets between the plate and the foot
for x0 in (-12, 8):
    pts = [(x0, 5, 5), (x0, 40, 5), (x0, 40, 6), (x0, 6, 30), (x0, 5, 30)]
    face = make_face(Polyline(*pts, close=True))
    body += extrude(face, amount=4, dir=(1, 0, 0))

# M5 bolt holes, vertical
for x in (-25, 25):
    body -= Pos(x, 25, 5) * Cylinder(radius=2.75, height=20)

# M4 motor screw holes, parallel to Y
for x in (-15, 15):
    body -= Pos(x, 3, 35) * Rot(90, 0, 0) * Cylinder(radius=2.25, height=20)

# Shaft and coupling clearance
body -= Pos(0, 22.5, 35) * Rot(90, 0, 0) * Cylinder(radius=7.5, height=55)

result = body.solids()[0]
