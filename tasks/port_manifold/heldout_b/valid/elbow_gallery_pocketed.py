"""Pipe-run style: 6.4 mm cylinder-and-sphere elbows, weight-saving pockets, ringed bolt boss."""
from build123d import *

R = 3.2


def seg(a, b, r=R):
    a, b = Vector(*a), Vector(*b)
    d = b - a
    return Solid.make_cylinder(r, d.length, Plane(origin=a, z_dir=d.normalized()))


def run(pts):
    out = []
    for a, b in zip(pts, pts[1:]):
        out.append(seg(a, b))
    for p in pts[1:-1]:
        out.append(Pos(*p) * Sphere(R))
    return out


parts = []
# port bores with 118 degree-like drill points
for start, d, depth in [((-30, -8, 10), (1, 0, 0), 12.0), ((30, 8, 20), (-1, 0, 0), 10.0),
                        ((0, 11, 30), (0, 0, -1), 9.0)]:
    s, d = Vector(*start), Vector(*d)
    end = s + d * depth
    parts.append(seg(s, end, 4.0))
    parts.append(Pos(*end) * Sphere(4.0))

J = (0, 11, 17)
parts += run([(-18, -8, 10), (-18, -8, 18), (-12, 3, 18), J])
parts += run([(20, 8, 20), (13, 8, 20), (8, 11, 17), J])
parts += run([(0, 11, 21), J, (0, 11, 9)])         # short blind sump below the junction
parts.append(Pos(*J) * Sphere(4.2))
fluid = parts[0].fuse(*parts[1:])

body = Box(60, 40, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))
body = fillet(body.edges().filter_by(Axis.Z), 2.5)


def cuboid(x0, x1, y0, y1, z0, z1):
    return Pos(x0, y0, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=(Align.MIN,) * 3)


# pockets
body -= cuboid(-21, 21, 17.9, 25, 4, 24)          # rear face, 2.7 mm behind the junction ball
body -= cuboid(11, 24, -25, -4, 5, 35)           # front right, open above
body -= cuboid(-23, 22, 5, 14.5, -5, 5)            # underside, between the feet
body -= fluid

# bolt boss: seat at z = 8, ring groove leaves 2.7 mm of wall over the lowest 5 mm
ring = Pos(0, -6, -1) * Cylinder(8.0, 6.2, align=(Align.CENTER, Align.CENTER, Align.MIN))
ring -= Pos(0, -6, -2) * Cylinder(6.0, 10, align=(Align.CENTER, Align.CENTER, Align.MIN))
body -= ring
body -= Pos(0, -6, 15) * Cylinder(3.3, 40)
body -= Pos(0, -6, 8) * Cylinder(5.75, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

result = body.solids()[0]
