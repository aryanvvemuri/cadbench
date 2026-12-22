"""VALID. Dovetail slide: the lid has bevelled long edges that run in an
undercut slot in the box; no rectangular lips.
"""
from build123d import *


def block(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def prism_x(pts, x0, x1):
    face = make_face(Polyline(*[(x0, y, z) for y, z in pts], close=True))
    return extrude(face, amount=x1 - x0, dir=(1, 0, 0))


box = block(-37, 37, -25, 25, 0, 27)
box -= block(-32.25, 32.25, -18.25, 18.25, 2.9, 28)

# slot: 0.3 mm sideways clearance to the lid, narrowing upwards at 45 degrees
groove = [(-22.3, 20.3), (22.3, 20.3), (22.3, 22.3), (20.3, 24.3), (20.3, 28),
          (-20.3, 28), (-20.3, 24.3), (-22.3, 22.3)]
box -= prism_x(groove, -34.5, 38)

# 1.8 mm upright edge, then a 45 degree bevel: no knife edge on the lid
lid = prism_x([(-22, 20.5), (22, 20.5), (22, 22.3), (20, 24.3),
               (-20, 24.3), (-22, 22.3)], -34.3, 37)

result = {"box": box, "lid": lid}
