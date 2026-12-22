# Dovetail-slide box. The floor is a thin raised deck standing on four corner feet.
from build123d import *

GAP = 0.15

def block(x0, x1, y0, y1, z0, z1):
    return Solid.make_box(x1 - x0, y1 - y0, z1 - z0, Plane((x0, y0, z0)))

def yz_prism(pts, x0, x1):
    f = Face(Wire.make_polygon([(x0, y, z) for y, z in pts], close=True))
    return Solid.extrude(f, Vector(x1 - x0, 0, 0))

# ---- box ----
XI = 32.15      # inner half length
YI = 18.15      # inner half width
XP = XI + 1.65  # outer face of the +x end wall
body = block(-35.6, XP, -23.8, 23.8, 1.35, 27.9)
body -= block(-XI, XI, -YI, YI, 3.0, 40)
# everything above the +x end wall is open (lid runs out here)
ZW = 21.0       # top of the +x end wall = ledge the lid rests near
# dovetail groove, open towards +x
ZB = ZW + GAP   # lid underside
groove = [(-22.0, ZW), (22.0, ZW), (22.0, ZB + 1.4), (20.0, 26.15), (20.0, 30),
          (-20.0, 30), (-20.0, 26.15), (-22.0, ZB + 1.4)]
body -= yz_prism(groove, -33.6, 40)
# feet
for sx in (-1, 1):
    for sy in (-1, 1):
        x = -35.6 if sx < 0 else XP - 9
        y = -23.8 if sy < 0 else 15.8
        body += block(x, x + 9, y, y + 8, 0, 1.6)

# ---- lid ----
yb = 22.0 - GAP
yt = yb - 2.0 * (26.0 - (ZB + 1.4)) / (26.15 - (ZB + 1.4))
lid = yz_prism([(-yb, ZB), (yb, ZB), (yb, ZB + 1.35), (19.83, 26.0),
                (-19.83, 26.0), (-yb, ZB + 1.35)], -33.6 + GAP, 36.0)
# pull ridge near the open end
lid += block(34.2, 36.0, -14, 14, 25.0, 28.4)
# shallow weight-saving dish in the lid top
lid -= block(-28, 28, -14, 14, ZB + 2.2, 40)

result = {"box": body, "lid": lid}
