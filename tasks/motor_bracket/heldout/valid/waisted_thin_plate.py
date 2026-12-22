from build123d import *

def cyl(p, d, r, L):
    return Solid.make_cylinder(r, L, Plane(origin=p, z_dir=d))

TP = 4.5   # upright plate
TF = 5.4   # foot
R = 6.0    # root fillet

# upright: a waisted, violin-like plate
with BuildSketch(Plane.XZ) as sk:
    with BuildLine():
        Line((-25, 0), (25, 0))
        ThreePointArc((25, 0), (17, 17), (22, 35))
        ThreePointArc((22, 35), (0, 55), (-22, 35))
        ThreePointArc((-22, 35), (-17, 17), (-25, 0))
    make_face()
plate = extrude(sk.sketch, amount=TP, dir=(0, 1, 0))

# foot: trapezoidal tongue out to two round ears
with BuildSketch(Plane.XY) as ft:
    Polygon((-25, 0), (25, 0), (33, 23), (33, 27), (25, 33), (-25, 33), (-33, 27), (-33, 23), align=None)
foot = extrude(ft.sketch, amount=TF)

# concave root fillet between plate and foot
# (kept narrower than the waist so that it never overhangs the plate edge)
root = Solid.make_box(34, R, R, Plane((-17, TP, TF))) - cyl((-18, TP + R, TF + R), (1, 0, 0), R, 36)
body = plate + foot + root

body -= cyl((0, -1, 35), (0, 1, 0), 7.5, 20)
for x in (-15, 15):
    body -= cyl((x, -1, 35), (0, 1, 0), 2.25, 20)
for x in (-25, 25):
    body -= cyl((x, 25, -1), (0, 0, 1), 2.75, 20)

result = body.solids()[0] if len(body.solids()) == 1 else body
