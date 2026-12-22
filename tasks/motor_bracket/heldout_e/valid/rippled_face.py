# VALID: upright whose front face ripples in both directions (lofted spline sections, 5 to 7.4 mm thick); flat plate at the screws.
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


import math

foot = box(-34, 34, 0, 37, 0, 6)
foot = fillet(foot.edges().filter_by(Axis.Z).group_by(Axis.Y)[-1], 4)


def section(z, phase):
    pts = [(x, 6.2 + 1.2 * math.sin(2 * math.pi * x / 18 + phase), z) for x in range(-22, 23, 2)]
    s = Spline(*pts)
    a, b = s @ 0, s @ 1
    return make_face(Wire([s, Line(b, (22, 0, z)), Line((22, 0, z), (-22, 0, z)), Line((-22, 0, z), a)]))


wall = loft([section(z, p) for z, p in ((5, 0.0), (10, 1.3), (15, 2.6), (20, 3.9), (24, 4.9))])
head = box(-22, 22, 0, 7.5, 24, 47)
part = foot + wall + head

# keep-out spaces and holes
for sx in (-1, 1):
    part -= zcyl(sx * 25, 25, -1, 6, 2.75)
    part -= zcyl(sx * 25, 25, 6, 61, 6.0)
    part -= ycyl(sx * 15, 35, -1, 7.5, 2.25)
    part -= ycyl(sx * 15, 35, 7.5, 46, 4.5)
part -= ycyl(0, 35, -1, 46, 7.6)
result = part.solids()[0] if len(part.solids()) == 1 else part
