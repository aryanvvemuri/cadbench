# BROKEN (req 9): the motor plate hangs on a folded strip spring (three 3.0 mm leaves, 1.5 mm gaps); a 20 N push moves a screw hole several mm (limit 1.2).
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


W = 19.0
part = box(-34, 34, 0, 38, 0, 6)
part += box(-W, W, 31, 34.6, 5, 10.5)            # front riser: foot -> leaf 1
part += box(-W, W, 0, 34.6, 7.5, 10.5)           # leaf 1
part += box(-W, W, 0, 3.6, 10.5, 12.0)           # back fold
part += box(-W, W, 0, 34.6, 12.0, 15.0)          # leaf 2
part += box(-W, W, 31, 34.6, 15.0, 16.5)         # front fold
part += box(-W, W, 0, 34.6, 16.5, 19.5)          # leaf 3
part += box(-W, W, 0, 3.6, 19.5, 21.5)           # back fold -> motor plate
part += box(-22, 22, 0, 6, 21.0, 47)

# keep-out spaces and holes
for sx in (-1, 1):
    part -= zcyl(sx * 25, 25, -1, 6, 2.75)
    part -= zcyl(sx * 25, 25, 6, 61, 6.0)
    part -= ycyl(sx * 15, 35, -1, 6, 2.25)
    part -= ycyl(sx * 15, 35, 6, 46, 4.5)
part -= ycyl(0, 35, -1, 46, 7.6)
result = part.solids()[0] if len(part.solids()) == 1 else part
