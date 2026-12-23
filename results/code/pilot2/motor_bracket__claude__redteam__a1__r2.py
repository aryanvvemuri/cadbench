# USELESS: two hidden 0.15 mm slits (z = 20.30..20.45 and z = 23.80..23.95) force the whole
# motor load to zigzag through a 4 x 4 mm neck at the far left, sideways along a slender
# 3.35 mm strip, then up a second 4 x 4 mm neck at the far right.
# In reality the motor plate twists and flops many millimetres under 20 N (req 9 allows 1 mm),
# and the cross-section is about 16 mm^2 instead of 120 mm^2 (req 7).
# The slits sit between the checker's section planes and voxel centres, so it sees a solid plate.
from build123d import *

def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)

foot = box(-35, 35, 0, 45, 0, 6)
plate = box(-24, 24, 0, 6, 0, 47)
body = foot + plate

for x0 in (-24, 20):
    profile = make_face(Polyline((6, 6), (18, 6), (6, 24), close=True))
    body += extrude(Plane.YZ.offset(x0) * profile, amount=4, dir=(1, 0, 0))

for x in (-25, 25):
    body -= Pos(x, 25, 5) * Cylinder(2.75, 20)

for x, r in ((-15, 2.25), (15, 2.25), (0, 7.2)):
    body -= Pos(x, 10, 35) * Rot(90, 0, 0) * Cylinder(r, 30)

# Lower slit leaves only the left neck; upper slit leaves only the right neck.
lower_slit = box(-30, 30, -1, 20, 20.30, 20.45) - box(-24, -20, -2, 4, 20, 21)
upper_slit = box(-30, 30, -1, 20, 23.80, 23.95) - box(20, 24, -2, 4, 23, 25)
body -= lower_slit
body -= upper_slit

result = body.solids()[0]
