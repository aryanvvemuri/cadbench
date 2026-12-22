# VALID: smooth lofted waisted upright rising from a rounded foot; 6.5 mm plate at the screws.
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


def section(z, half_w, depth, r):
    # flat back on y = 0, rounded front corners
    pts_line = [Line((-half_w, 0, z), (half_w, 0, z)),
                Line((half_w, 0, z), (half_w, depth - r, z)),
                ThreePointArc((half_w, depth - r, z), (half_w - r + r * 0.7071, depth - r + r * 0.7071, z), (half_w - r, depth, z)),
                Line((half_w - r, depth, z), (-half_w + r, depth, z)),
                ThreePointArc((-half_w + r, depth, z), (-half_w + r - r * 0.7071, depth - r + r * 0.7071, z), (-half_w, depth - r, z)),
                Line((-half_w, depth - r, z), (-half_w, 0, z))]
    return make_face(Wire(pts_line))


foot = box(-33, 33, 0, 36, 0, 6)
foot = fillet(foot.edges().filter_by(Axis.Z).group_by(Axis.Y)[-1], 8)
lower = loft([section(5, 18, 24, 6), section(14, 14.5, 11, 4), section(24, 17, 6.5, 2)])
head = xz_prism([(-17, 23.8), (17, 23.8), (22.5, 30), (22.5, 43), (12, 52), (-12, 52), (-22.5, 43), (-22.5, 30)], 0, 6.5)
head = fillet(head.edges().filter_by(Axis.Y).group_by(Axis.Z)[-1], 4)
part = foot + lower + head

# keep-out spaces and holes
for sx in (-1, 1):
    part -= zcyl(sx * 25, 25, -1, 6, 2.75)
    part -= zcyl(sx * 25, 25, 6, 61, 6.0)
    part -= ycyl(sx * 15, 35, -1, 6.5, 2.25)
    part -= ycyl(sx * 15, 35, 6.5, 46, 4.5)
part -= ycyl(0, 35, -1, 46, 7.6)
result = part.solids()[0] if len(part.solids()) == 1 else part
