# VALID: sheet-metal style - 5 mm bent sheet (6 mm inner radius) with 3.8 mm side flanges, windows and extra holes.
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


bend = Polyline((0, 0, 0), (0, 40, 0), (0, 40, 5.5), (0, 11, 5.5))
prof = make_face(Wire([Line((-34.8, 0, 0), (-34.8, 41, 0)),
                       Line((-34.8, 41, 0), (-34.8, 41, 5.5)),
                       Line((-34.8, 41, 5.5), (-34.8, 11, 5.5)),
                       ThreePointArc((-34.8, 11, 5.5), (-34.8, 11 - 6 * 0.7071, 11.5 - 6 * 0.7071), (-34.8, 5, 11.5)),
                       Line((-34.8, 5, 11.5), (-34.8, 5, 50)),
                       Line((-34.8, 5, 50), (-34.8, 0, 50)),
                       Line((-34.8, 0, 50), (-34.8, 0, 0))]))
part = extrude(prof, amount=69.6, dir=(1, 0, 0))
for x0 in (-34.8, 31.0):
    tri = yz_prism([(4, 4), (40, 4), (40, 6.5), (6, 42), (4, 42)], x0, x0 + 3.8)
    tri -= Pos(x0 + 1.9, 15, 17) * Rot(0, 90, 0) * Cylinder(5, 8)
    part += tri
for s in (-1, 1):
    part -= box(s * 16 - 6, s * 16 + 6, -1, 13, 14, 24)
    part -= zcyl(s * 12, 26, -1, 8, 4)
part -= ycyl(0, 17, -1, 13, 4)

# keep-out spaces and holes
for sx in (-1, 1):
    part -= zcyl(sx * 25, 25, -1, 5.5, 2.75)
    part -= zcyl(sx * 25, 25, 5.5, 61, 6.0)
    part -= ycyl(sx * 15, 35, -1, 5, 2.25)
    part -= ycyl(sx * 15, 35, 5, 46, 4.5)
part -= ycyl(0, 35, -1, 46, 7.6)
result = part.solids()[0] if len(part.solids()) == 1 else part
