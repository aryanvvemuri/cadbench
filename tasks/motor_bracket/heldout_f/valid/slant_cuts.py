# VALID: 6.5 mm plate with 45 deg slanted top cut and slanted side cuts, foot with bevelled ends and 45 deg front, 5 mm pointed rear fins.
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


foot = xz_prism([(-34.8, 0), (34.8, 0), (31.5, 6), (-31.5, 6)], 0, 42) & yz_prism([(0, 0), (42, 0), (36, 6), (0, 6)], -36, 36)
plate = yz_prism([(0, 0), (6.5, 0), (6.5, 47), (0, 53.5)], -24, 24)
plate &= xz_prism([(-24, 0), (24, 0), (24, 40), (15, 56), (-15, 56), (-24, 40)], -1, 10)
part = foot + plate
for x0 in (-18.5, 13.5):
    part += yz_prism([(5, 5), (32, 5), (32, 6), (6.5, 29.5), (5, 29.5)], x0, x0 + 5)

# keep-out spaces and holes
for sx in (-1, 1):
    part -= zcyl(sx * 25, 25, -1, 6, 2.75)
    part -= zcyl(sx * 25, 25, 6, 61, 6.0)
    part -= ycyl(sx * 15, 35, -1, 6.5, 2.25)
    part -= ycyl(sx * 15, 35, 6.5, 46, 4.5)
part -= ycyl(0, 35, -1, 46, 7.6)
result = part.solids()[0] if len(part.solids()) == 1 else part
