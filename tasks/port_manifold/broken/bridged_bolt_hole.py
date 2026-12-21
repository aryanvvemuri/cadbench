"""BROKEN (looks right, fails). The bolt hole is open at both ends but has a
1 mm solid web across it at z = 13..14, so no bolt can pass through
(requirement 6).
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


bolt_hole = rod((0, 0, -1), (0, 0, 31), 6.6)

boss = rod((0, 0, 0), (0, 0, 30), 13)                   # wall round the bolt hole
chamber = block(-19, 19, -14.5, 14.5, 5, 21.5) - boss

part = block(-30, 30, -19.5, 19.5, 0, 30) - (bolt_hole - block(-4, 4, -4, 4, 13, 14)) - chamber
part -= rod((-30, -8, 10), (-18, -8, 10), 8)            # port A
part -= rod((30, 8, 20), (12, 8, 20), 8)                # port B
part -= rod((0, 11, 30), (0, 11, 20), 8)                # port C

result = part
