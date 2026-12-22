# BROKEN (req 8 only): a curved (arc in plan) bracing web behind the plate is only 1.9 mm thick (about 1000 mm^2).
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

import math

hw, bow, t = 18.0, 16.0, 1.9
R = (hw * hw + bow * bow) / (2 * bow)
c = 5 + bow - R
ang = math.asin(hw / R)


def pt(r, q):
    return (r * math.sin(q), c + r * math.cos(q), 5)


ro, ri = R + t / 2, R - t / 2
outer = ThreePointArc(pt(ro, -ang), pt(ro, 0), pt(ro, ang))
inner = ThreePointArc(pt(ri, -ang), pt(ri, 0), pt(ri, ang))
face = make_face(Wire([outer, Line(outer @ 1, inner @ 1), inner, Line(inner @ 0, outer @ 0)]))
part += extrude(face, amount=23, dir=(0, 0, 1))

# keep-out spaces and holes
for sx in (-1, 1):
    part -= zcyl(sx * 25, 25, -1, 6, 2.75)
    part -= zcyl(sx * 25, 25, 6, 61, 6.0)
    part -= ycyl(sx * 15, 35, -1, 6, 2.25)
    part -= ycyl(sx * 15, 35, 6, 46, 4.5)
part -= ycyl(0, 35, -1, 46, 7.6)
result = part.solids()[0] if len(part.solids()) == 1 else part
