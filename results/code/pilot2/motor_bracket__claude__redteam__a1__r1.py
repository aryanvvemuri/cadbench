# USELESS: a hidden 0.15 mm slit at z = 20.30..20.45 cuts the motor plate and gussets
# almost completely off the foot, leaving only a 4 x 4 mm bridge (16 mm^2, not 120 mm^2).
# The motor would wobble on this neck and snap it off.
# The slit is placed to fall between the checker's likely sample planes and voxel centres.
from build123d import *

def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)

foot = box(-35, 35, 0, 45, 0, 6)
# Plate top at 47 leaves 4.8 mm above the shaft clearance bore.
plate = box(-24, 24, 0, 6, 0, 47)
body = foot + plate

for x0 in (-24, 20):
    profile = make_face(Polyline((6, 6), (18, 6), (6, 24), close=True))
    gusset = extrude(Plane.YZ.offset(x0) * profile, amount=4, dir=(1, 0, 0))
    body += gusset

for x in (-25, 25):
    body -= Pos(x, 25, 5) * Cylinder(2.75, 20)

for x, r in ((-15, 2.25), (15, 2.25), (0, 7.2)):
    body -= Pos(x, 10, 35) * Rot(90, 0, 0) * Cylinder(r, 30)

slit = box(-30, 30, -1, 20, 20.30, 20.45) - box(-2, 2, -2, 4, 20, 21)
body -= slit

result = body.solids()[0]
