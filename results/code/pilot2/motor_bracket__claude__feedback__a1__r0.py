from build123d import *

def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)

# foot and motor plate
body = box(-35, 35, 0, 45, 0, 6) + box(-35, 35, 0, 6, 0, 45)

# side gussets, outboard of the bolt driver columns
for x0 in (-35, 31):
    profile = make_face(Polyline(
        (x0, 5, 5), (x0, 42, 5), (x0, 6, 45), (x0, 5, 45), close=True))
    body += extrude(profile, amount=4, dir=(1, 0, 0))

# M5 bolt holes
for x in (-25, 25):
    body -= Pos(x, 25, 3) * Cylinder(2.75, 20)

# M4 motor screw holes (along Y)
for x in (-15, 15):
    body -= Pos(x, 3, 35) * Rot(90, 0, 0) * Cylinder(2.25, 20)

# shaft and coupling clearance
body -= Pos(0, 22.5, 35) * Rot(90, 0, 0) * Cylinder(7.25, 60)

result = body.clean()
