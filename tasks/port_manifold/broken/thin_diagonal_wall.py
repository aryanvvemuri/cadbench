"""BROKEN (looks right, fails). A notch along the bottom edge has its inside
corner 3.96 mm in y and in z from the axis of the port A passage, leaving 1.6 mm
of material diagonally (requirement 7). Measured along y or z no wall is under
3.9 mm.
"""
from build123d import *


def block(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def rod(p, q, d):
    """Cylinder of diameter d from point p to point q."""
    p, q = Vector(p), Vector(q)
    return Solid.make_cylinder(d / 2, (q - p).length, Plane(origin=p, z_dir=(q - p).normalized()))


def path(pts, d):
    """Round passage along a polyline, with ball joints at the bends."""
    parts = [rod(a, b, d) for a, b in zip(pts, pts[1:])]
    parts += [Pos(*p) * Sphere(d / 2) for p in pts[1:-1]]
    return parts


bolt_hole = rod((0, -6, -1), (0, -6, 31), 6.6)

HUB = (0, 11, 15)
route_a = [(-30, -8, 10), (-16, -8, 10), (-16, 11, 15), HUB]
route_b = [(30, 8, 20), (16, 8, 20), (16, 11, 15), HUB]
route_c = [(0, 11, 30), HUB]

part = block(-30, 30, -20, 20, 0, 30) - bolt_hole
for tool in path(route_a, 8) + path(route_b, 8) + path(route_c, 8):
    part -= tool
part -= Pos(*HUB) * Sphere(4)
part -= block(-25, -18, -21, -8 - 3.96, -1, 10 - 3.96)

result = part
