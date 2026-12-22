# The lid is a C-shaped cap that wraps the outside of the box and hooks under
# two external rails. A flange hanging over the +x end is the closing stop.
from build123d import *

G = 0.3

def block(x0, x1, y0, y1, z0, z1):
    return Solid.make_box(x1 - x0, y1 - y0, z1 - z0, Plane((x0, y0, z0)))

XI, YI = 32.3, 18.3
XO, YO = XI + 2.0, YI + 2.0
ZT = 21.5                       # top of the box walls

# ---- box ----
box = block(-XO, XO, -YO, YO, 0, ZT) - block(-XI, XI, -YI, YI, 3, ZT + 1)
for s in (-1, 1):
    # rail with a 45 degree underside
    pts = [(s * (YO - 0.01), 13.9), (s * (YO + 2.2), 16.1),
           (s * (YO + 2.2), 18.1), (s * (YO - 0.01), 18.1)]
    f = Face(Wire.make_polygon([(-XO, y, z) for y, z in pts], close=True))
    box += Solid.extrude(f, Vector(2 * XO, 0, 0))

# ---- lid ----
ys = YO + 2.2 + G               # inner face of the skirts
ya = ys + 2.0                   # outer face
xe = XO + G + 2.0               # +x end of the lid
lid = block(-XO, xe, -ya, ya, ZT + G, ZT + G + 2.0)
for s in (-1, 1):
    # skirt + hook as one profile; hook top follows the rail's 45 degree face
    d = G * 1.41421356          # vertical offset giving a normal gap of G
    pts = [(s * ya, ZT + G + 0.01),
           (s * ys, ZT + G + 0.01),
           (s * ys, 16.1 - d + 0.0),
           (s * (YO + G), 13.9 + G - d),
           (s * (YO + G), 10.0),
           (s * ya, 10.0)]
    f = Face(Wire.make_polygon([(-XO, y, z) for y, z in pts], close=True))
    lid += Solid.extrude(f, Vector(xe + XO, 0, 0))
# closing flange over the +x end wall
lid += block(XO + G, xe, -ys - 0.01, ys + 0.01, 16.5, ZT + G + 0.01)
# grip ribs on top
for x in (20.0, 25.0, 30.0):
    lid += block(x, x + 2.0, -15, 15, ZT + G + 1.9, ZT + G + 3.4)

result = {"box": box, "lid": lid}
