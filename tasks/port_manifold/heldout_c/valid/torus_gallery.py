"""A vertical ring gallery fed by inclined drillings from all three ports."""
from build123d import *


def rod(a, b, r):
    a, b = Vector(*a), Vector(*b)
    d = b - a
    return Solid.make_cylinder(r, d.length, Plane(origin=a, z_dir=d.normalized()))


def ball(p, r):
    return Pos(*p) * Sphere(r)


CY, CZ, RR, r = 9.0, 12.5, 6.0, 3.3
ring = Pos(0, CY, CZ) * Rot(90, 0, 0) * Torus(RR, r)
parts = [rod((-30, -8, 10), (-17, -8, 10), 4.0), ball((-17, -8, 10), 4.0),
         rod((-17, -8, 10), (-6, CY, CZ), r), ball((-6, CY, CZ), 3.6),
         rod((30, 8, 20), (16, 8, 20), 4.0), ball((16, 8, 20), 4.0),
         rod((16, 8, 20), (6, CY, CZ), r), ball((6, CY, CZ), 3.6),
         rod((0, 11, 30), (0, 11, 21), 4.0), ball((0, 11, 21), 4.0),
         rod((0, 11, 21), (0, CY, CZ + RR), r), ball((0, CY, CZ + RR), 3.6)]
fluid = ring.fuse(*parts)

body = Box(60, 40, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))
body = fillet(body.edges().filter_by(Axis.Z), 3.0)
body = fillet(body.faces().sort_by(Axis.Z)[-1].edges(), 1.0)
body -= fluid
body -= Pos(0, -6, 15) * Cylinder(3.3, 40)
body -= Pos(0, -6, 10) * Cylinder(6.0, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))
# shallow round relief in the underside, away from the four corners
body -= Pos(14, -20, 0) * Sphere(5.0)
body -= Pos(-14, -20, 0) * Sphere(5.0)

result = body.solids()[0]
