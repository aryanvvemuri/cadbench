# VALID: revolved round motor flange with stiffening rim, on a tapered neck with two round inclined struts.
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


# flange revolved about the motor shaft axis (parallel to Y through x=0, z=35)
prof = make_face(Polyline((7.6, 0, 35), (23.5, 0, 35), (23.5, 9.5, 35), (20.2, 9.5, 35),
                          (20.2, 6, 35), (7.6, 6, 35), close=True))
flange = revolve(prof, axis=Axis((0, 0, 35), (0, 1, 0)))
foot = box(-34.5, 34.5, 0, 38, 0, 6.5)
foot = fillet(foot.edges().filter_by(Axis.Z), 7)
neck = xz_prism([(-19, 3), (19, 3), (12.5, 24), (-12.5, 24)], 0, 8)
part = foot + neck + flange
for s in (-1, 1):
    a = Vector(s * 15.5, 4, 22)
    b = Vector(s * 13, 33, 4)
    d = b - a
    part += extrude(Plane(origin=a, z_dir=d.normalized()) * Circle(4.2), amount=d.length)
part = part & box(-35, 35, 0, 45, 0, 60)
for x, z in ((0, 52), (-12, 48), (12, 48)):
    part -= ycyl(x, z, -1, 12, 2.0)

# keep-out spaces and holes
for sx in (-1, 1):
    part -= zcyl(sx * 25, 25, -1, 6.5, 2.75)
    part -= zcyl(sx * 25, 25, 6.5, 61, 6.0)
    part -= ycyl(sx * 15, 35, -1, 6, 2.25)
    part -= ycyl(sx * 15, 35, 6, 46, 4.5)
part -= ycyl(0, 35, -1, 46, 7.6)
result = part.solids()[0] if len(part.solids()) == 1 else part
