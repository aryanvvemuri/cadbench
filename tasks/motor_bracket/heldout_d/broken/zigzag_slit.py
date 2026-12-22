# BROKEN (req 7/10): a 0.28 mm wide zigzag slit (z 13.1..19.5) cuts the upright and gussets; two 3 x 6 mm posts (about 36 mm^2 < 105) remain.
from build123d import *


def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def zcyl(x, y, z0, z1, r):
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(r, z1 - z0)


def ycyl(x, z, y0, y1, r):
    return Pos(x, (y0 + y1) / 2, z) * Rot(90, 0, 0) * Cylinder(r, y1 - y0)


def yz_prism(pts, x0, x1):
    """Polygon given as (y, z) points, extruded from x0 to x1."""
    f = make_face(Polyline(*[(x0, y, z) for y, z in pts], close=True))
    return extrude(f, amount=x1 - x0, dir=(1, 0, 0))


def xz_prism(pts, y0, y1):
    """Polygon given as (x, z) points, extruded from y0 to y1."""
    f = make_face(Polyline(*[(x, y0, z) for x, z in pts], close=True))
    return extrude(f, amount=y1 - y0, dir=(0, 1, 0))


foot = box(-34, 34, 0, 37, 0, 6)
part = foot + box(-22, 22, 0, 6, 0, 47)
for x0 in (-19.3, 14.8):
    part += yz_prism([(5, 5), (35, 5), (35, 7), (6, 29), (5, 29)], x0, x0 + 4.5)

top = [(-24 + 6 * i, 13.5 if i % 2 == 0 else 19.5) for i in range(9)]
slit = xz_prism(top + [(x, z - 0.4) for x, z in reversed(top)], -1, 40)
for s in (-1, 1):
    slit -= box(s * 9 - 1.5, s * 9 + 1.5, -2, 6, 8, 28)
part -= slit

# keep-out spaces and holes
for sx in (-1, 1):
    part -= zcyl(sx * 25, 25, -1, 6, 2.75)
    part -= zcyl(sx * 25, 25, 6, 61, 6.0)
    part -= ycyl(sx * 15, 35, -1, 6, 2.25)
    part -= ycyl(sx * 15, 35, 6, 46, 4.5)
part -= ycyl(0, 35, -1, 46, 7.6)
result = part.solids()[0] if len(part.solids()) == 1 else part
