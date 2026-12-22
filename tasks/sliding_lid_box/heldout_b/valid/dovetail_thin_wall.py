"""Thin-walled box with 30 degree dovetail rails and a small running clearance."""
import math
from build123d import *

G = 0.108                      # clearance
WALL = 1.6                     # outer walls
XI, YI = 32.05, 18.05          # pocket half sizes
ZL0, ZL1 = 21.0, 24.6          # lid bottom / top
t = math.tan(math.radians(30))
YB = 21.6                      # lid half width at the bottom
YT = YB - (ZL1 - ZL0) * t      # and at the top


def cuboid(x0, x1, y0, y1, z0, z1):
    return Pos(x0, y0, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=(Align.MIN,) * 3)


def prism_x(pts, x0, x1):
    face = make_face(Polyline(*[(x0, y, z) for y, z in pts], close=True))
    return extrude(face, amount=x1 - x0, dir=(1, 0, 0))


XO = XI + WALL
YO = 23.6
outer = cuboid(-XO - 0.4, XO, -YO, YO, 0, ZL1)
outer = fillet(outer.edges().filter_by(Axis.Z), 1.2)
box = outer - cuboid(-XI, XI, -YI, YI, 3, 40)

# dovetail slot: flanks offset horizontally so the normal clearance is G
dy = G / math.cos(math.radians(30))
zf = ZL0 - G                   # ledge the lid rests on (G below it)
slot = prism_x(
    [(-(YB + dy + (ZL0 - zf) * t), zf), (YB + dy + (ZL0 - zf) * t, zf),
     (YB + dy - (26 - ZL0) * t, 26), (-(YB + dy - (26 - ZL0) * t), 26)],
    -XI - 0.2, 40)
box -= slot

lid = prism_x([(-YB, ZL0), (YB, ZL0), (YT, ZL1), (-YT, ZL1)], -XI - 0.2 + G, XO)
# shallow finger dimple
lid -= Pos(27, 0, ZL1 + 6.4) * Sphere(8.0)

result = {"box": box.solids()[0], "lid": lid.solids()[0]}
