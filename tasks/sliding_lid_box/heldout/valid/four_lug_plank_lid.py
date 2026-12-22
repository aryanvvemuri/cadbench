# Splay-sided box; the flat ribbed lid runs between two curbs and is held down
# by four separate lugs that reach in over its edges.
from build123d import *

G = 0.2

def block(x0, x1, y0, y1, z0, z1):
    return Solid.make_box(x1 - x0, y1 - y0, z1 - z0, Plane((x0, y0, z0)))

def yz_prism(pts, x0, x1):
    f = Face(Wire.make_polygon([(x0, y, z) for y, z in pts], close=True))
    return Solid.extrude(f, Vector(x1 - x0, 0, 0))

XS = -33.85                       # face of the closing stop
XP = 33.95                        # outer face of the +x end wall
# ---- box ----
box = yz_prism([(-21.5, 0), (21.5, 0), (24.2, 23.0), (-24.2, 23.0)], -35.8, XP)
box -= block(-32.2, 32.2, -18.2, 18.2, 3.0, 40)
ZL = 21.0                          # ledge / top of the +x end wall
box -= block(XS, 40, -21.7, 21.7, ZL, 40)
ZB = ZL + G                        # lid underside
ZU = ZB + 1.7                      # lid top
ZG = ZU + G                        # underside of the lugs
# raised -x end
box += block(-35.8, XS, -23.0, 23.0, 22.0, 26.0)
# four lugs
for x in (-27.0, 19.0):
    for s in (-1, 1):
        y0, y1 = sorted((s * 19.4, s * 24.2))
        box += block(x, x + 9.0, y0, y1, 23.0, ZG + 1.8) - block(
            x - 1, x + 10, -21.7, 21.7, 22.0, ZG)
# scallops in the underside of the -x and +x faces (decoration, outside only)
for s in (-1, 1):
    box -= Solid.make_cylinder(4.0, 80, Plane(origin=(-40, s * 7.0, -2.8), z_dir=(1, 0, 0)))

# ---- lid ----
lid = block(XS + G, 36.0, -21.7 + G, 21.7 - G, ZB, ZU)
for y in (-13.0, 0.0, 13.0):
    lid += block(XS + 2, 30.0, y - 1.0, y + 1.0, ZU - 0.01, ZU + 2.0)
lid += block(34.2, 36.0, -16, 16, ZU - 0.01, 27.0)

result = {"box": box, "lid": lid}
