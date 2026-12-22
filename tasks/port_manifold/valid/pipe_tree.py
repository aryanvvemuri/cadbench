"""VALID. Skeletal pipework: thick-walled tubes joined at a junction, with round
sealing flanges, a bolt boss and a thin base plate.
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

J = (0, 11, 16)
route_a = [(-30, -8, 10), (-20, -8, 10), (-12, 4, 13), (-6, 12, 15), J]
route_b = [(30, 8, 20), (20, 8, 20), (10, 12, 18), J]
route_c = [(0, 11, 30), J]
routes = [route_a, route_b, route_c]

part = block(-22, 22, -14, 18, 0, 5) + rod((0, -6, 0), (0, -6, 22), 13)     # base plate, bolt boss
for r in routes:
    for piece in path(r, 14):                           # 3 mm pipe wall
        part += piece
part += Pos(*J) * Sphere(7)
part += rod((-30, -8, 10), (-22, -8, 10), 16)           # sealing flanges
part += rod((30, 8, 20), (22, 8, 20), 16)
part += rod((0, 11, 30), (0, 11, 22), 16)

for r in routes:
    for piece in path(r, 8):
        part -= piece
part -= Pos(*J) * Sphere(4)
part -= bolt_hole

result = part
