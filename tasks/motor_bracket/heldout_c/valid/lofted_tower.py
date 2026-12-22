"""A single lofted tower from the foot to the motor face, then bored and relieved."""
from build123d import *


def cyl_y(x, z, r, y0, y1):
    return Solid.make_cylinder(r, y1 - y0, Plane(origin=(x, y0, z), x_dir=(1, 0, 0), z_dir=(0, 1, 0)))


s0 = Pos(0, 13, 3.0) * RectangleRounded(30, 26, 8)
s1 = Pos(0, 7.5, 18) * RectangleRounded(26, 15, 6)
s2 = Pos(0, 2.3, 31) * RectangleRounded(44.5, 8.6, 3)
s3 = Pos(0, 2.3, 46.3) * RectangleRounded(44.5, 8.6, 3)
tower = loft([s0.face(), s1.face(), s2.face()]) + loft([s2.face(), s3.face()], ruled=True)

with BuildSketch() as fs:
    with BuildLine():
        Polyline((-12, 0), (12, 0), (31, 17))
        ThreePointArc((31, 17), (30, 32), (18, 30))
        ThreePointArc((18, 30), (0, 27), (-18, 30))
        ThreePointArc((-18, 30), (-30, 32), (-31, 17))
        Line((-31, 17), (-12, 0))
    make_face()
foot = extrude(fs.sketch, amount=6.5)

body = tower + foot
body &= Box(70, 45, 60, align=(Align.CENTER, Align.MIN, Align.MIN))
body -= cyl_y(0, 35, 7.6, -1, 46)
for s in (-1, 1):
    body -= cyl_y(s * 15, 35, 2.3, -1, 46)
    body -= cyl_y(s * 15, 35, 4.5, 6.6, 46)
    body -= Pos(s * 25, 25, -1) * Cylinder(2.75, 12, align=(Align.CENTER, Align.CENTER, Align.MIN))
    body -= Pos(s * 25, 25, 6.5) * Cylinder(5.8, 56, align=(Align.CENTER, Align.CENTER, Align.MIN))

result = body.solids()[0]
