# VALID: two 12 x 8 mm columns, each a loft twisted 40 degrees (opposite hands), carrying a flat 6.5 mm motor plate.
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
foot = fillet(foot.edges().filter_by(Axis.Z).group_by(Axis.Y)[-1], 4)


def section(x, z, angle):
    return Pos(x, 9, z) * Rot(0, 0, angle) * Rectangle(12, 8)


part = foot
for s in (-1, 1):
    part += loft([section(s * 13, z, s * a) for z, a in ((5, -20), (12, -10), (18, 10), (23, 20))])
head = box(-22, 22, 0, 6.5, 23, 47)
head = fillet(head.edges().filter_by(Axis.Y).group_by(Axis.Z)[-1], 5)
# carry the columns (which reach back to y = 9) into the plate
bridge = yz_prism([(0, 23), (13, 23), (13, 26.5), (7, 30.5), (0, 30.5)], -21, 21)
part += head + bridge

# keep-out spaces and holes
for sx in (-1, 1):
    part -= zcyl(sx * 25, 25, -1, 6, 2.75)
    part -= zcyl(sx * 25, 25, 6, 61, 6.0)
    part -= ycyl(sx * 15, 35, -1, 6.5, 2.25)
    part -= ycyl(sx * 15, 35, 6.5, 46, 4.5)
part -= ycyl(0, 35, -1, 46, 7.6)
result = part.solids()[0] if len(part.solids()) == 1 else part
