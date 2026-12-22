# VALID: bevelled lofted foot, tapered lofted upright and a motor plate with 72 deg pointed side ears.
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


def rect(z, hw, y0, y1):
    return make_face(Polyline((-hw, y0, z), (hw, y0, z), (hw, y1, z), (-hw, y1, z), close=True))


foot = loft([rect(0, 34.8, 0, 42), rect(6, 31.5, 0, 36)], ruled=True)
neck = loft([rect(5, 20, 0, 22), rect(24, 16, 0, 6.5)], ruled=True)
head = xz_prism([(-16, 23), (16, 23), (22, 30), (33, 38), (22, 46), (16, 52), (-16, 52), (-22, 46), (-33, 38), (-22, 30)], 0, 6.5)
part = foot + neck + head

# keep-out spaces and holes
for sx in (-1, 1):
    part -= zcyl(sx * 25, 25, -1, 6, 2.75)
    part -= zcyl(sx * 25, 25, 6, 61, 6.0)
    part -= ycyl(sx * 15, 35, -1, 6.5, 2.25)
    part -= ycyl(sx * 15, 35, 6.5, 46, 4.5)
part -= ycyl(0, 35, -1, 46, 7.6)
result = part.solids()[0] if len(part.solids()) == 1 else part
