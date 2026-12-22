# VALID: upright corrugated in plan (sine, period 22 mm, 4.2 mm thick square to the surface) under a flat 7 mm motor plate.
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

HW, AMP, PER, T, YC = 27.5, 2.2, 22.0, 4.2, 4.8
front, back = [], []
for i in range(81):
    x = -HW + 2 * HW * i / 80
    k = 2 * math.pi / PER
    y = YC + AMP * math.cos(k * x)
    dy = -AMP * k * math.sin(k * x)
    n = math.hypot(1, dy)
    front.append((x - dy / n * T / 2, y + 1 / n * T / 2, 5))
    back.append((x + dy / n * T / 2, y - 1 / n * T / 2, 5))
f, b = Spline(*front), Spline(*back)
face = make_face(Wire([f, Line(f @ 1, b @ 1), b, Line(b @ 0, f @ 0)]))
wall = extrude(face, amount=18, dir=(0, 0, 1))
head = box(-28, 28, 0, 7, 23, 47)
head = fillet(head.edges().filter_by(Axis.Y).group_by(Axis.Z)[-1], 6)
part = foot + wall + head

# keep-out spaces and holes
for sx in (-1, 1):
    part -= zcyl(sx * 25, 25, -1, 6, 2.75)
    part -= zcyl(sx * 25, 25, 6, 61, 6.0)
    part -= ycyl(sx * 15, 35, -1, 7, 2.25)
    part -= ycyl(sx * 15, 35, 7, 46, 4.5)
part -= ycyl(0, 35, -1, 46, 7.6)
result = part.solids()[0] if len(part.solids()) == 1 else part
