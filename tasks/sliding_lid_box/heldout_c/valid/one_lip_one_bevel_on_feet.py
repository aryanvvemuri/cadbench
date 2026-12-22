"""Asymmetric rails (square lip one side, 45 degree bevel over a short land the other), thin floor on four round feet."""
from build123d import *


def cuboid(x0, x1, y0, y1, z0, z1):
    return Pos(x0, y0, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=(Align.MIN,) * 3)


def prism_x(pts, x0, x1):
    f = make_face(Polyline(*[(x0, y, z) for y, z in pts], close=True))
    return extrude(f, amount=x1 - x0, dir=(1, 0, 0))


# floor is 1.6 thick, carried 1.4 above the table by four feet
box = cuboid(-35, 34, -23.2, 23.2, 1.4, 28.5)
for x in (-29, 28):
    for y in (-17, 17):
        box += Pos(x, y, 0) * Cylinder(5.0, 2.4, align=(Align.CENTER, Align.CENTER, Align.MIN))
box -= cuboid(-32.15, 32.15, -18.15, 18.15, 3.0, 40)

G = 0.15
ZB, ZT = 21.0, 24.0
# 45 degree face of the lid: y + z = K, above a vertical land
K = 21.2 + ZB + 1.5
KS = K + G * 1.4142
# slot: lip with a flat underside on -y, vertical land then 45 degree flank on +y
slot = prism_x([(-20.9, ZB - G), (21.2 + G, ZB - G), (21.2 + G, KS - 21.2 - G), (KS - 26.5, 26.5),
                (-18.8, 26.5), (-18.8, ZT + G), (-20.9, ZT + G)], -32.9, 40)
box -= slot
box -= cuboid(32.15, 40, -20.9, 18.0, ZB - G, 40)
box -= cuboid(32.15, 40, -18.9, 18.0, 20.85, 40)

lid = prism_x([(-20.75, ZB), (21.2, ZB), (21.2, ZB + 1.5), (K - ZT, ZT), (-20.75, ZT)], -32.75, 34.0)
knob = Pos(29, 0, 23.8) * Cylinder(5.0, 3.6, align=(Align.CENTER, Align.CENTER, Align.MIN))
knob = fillet(knob.edges().sort_by(Axis.Z)[-1], 1.2)
lid += knob

result = {"box": box.solids()[0], "lid": lid.solids()[0]}
