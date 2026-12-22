# VALID: open truss - two posts with X bracing, rear diagonal struts and a tie, 6 mm thick frame.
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


foot = box(-34, 34, 0, 40, 0, 6) - box(-9, 9, 12, 30, -1, 7)
part = foot
for s in (-1, 1):
    part += xz_prism([(s * 11, 3), (s * 18, 3), (s * 18, 31), (s * 11, 31)], 0, 6)
    # X braces in the frame plane
    part += xz_prism([(-s * 16, 3), (-s * 9, 3), (s * 16, 30), (s * 9, 30)], 0, 6)
    # inclined rear struts
    part += yz_prism([(4, 21), (4, 29), (8, 29), (37, 6), (37, 4), (28, 4)], s * 16.5 - 2.5, s * 16.5 + 2.5)
part += box(-21.5, 21.5, 0, 6, 23.5, 44)
part += xz_prism([(-21.5, 43), (21.5, 43), (8, 53), (-8, 53)], 0, 6)
part -= ycyl(0, 48, -1, 7, 1.8)

# keep-out spaces and holes
for sx in (-1, 1):
    part -= zcyl(sx * 25, 25, -1, 6, 2.75)
    part -= zcyl(sx * 25, 25, 6, 61, 6.0)
    part -= ycyl(sx * 15, 35, -1, 6, 2.25)
    part -= ycyl(sx * 15, 35, 6, 46, 4.5)
part -= ycyl(0, 35, -1, 46, 7.6)
result = part.solids()[0] if len(part.solids()) == 1 else part
