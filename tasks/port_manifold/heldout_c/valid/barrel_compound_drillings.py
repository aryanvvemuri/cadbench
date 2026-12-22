"""Lying barrel body with port bosses; compound-angle drillings run past one another."""
from build123d import *


def rod(a, b, r):
    a, b = Vector(*a), Vector(*b)
    d = b - a
    return Solid.make_cylinder(r, d.length, Plane(origin=a, z_dir=d.normalized()))


def drill(a, b, r):
    """blind drilling with a 118 degree point beyond b"""
    a, b = Vector(*a), Vector(*b)
    u = (b - a).normalized()
    tip = Solid.make_cone(r, 0.0, r * 0.6, Plane(origin=b, z_dir=u))
    return rod(a, b, r) + tip


barrel = Solid.make_cylinder(19.6, 52, Plane(origin=(-26, 0, 13.5), z_dir=(1, 0, 0)))
barrel = chamfer(barrel.edges(), 1.5)
body = barrel
body += rod((-30, -8, 10), (-20, -8, 10), 8.2)       # port A boss
body += rod((30, 8, 20), (20, 8, 20), 8.2)           # port B boss
body += Pos(0, 11, 16) * Cylinder(8.4, 14, align=(Align.CENTER, Align.CENTER, Align.MIN))
body &= Box(60, 40, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

J = (1.0, 11.0, 13.0)
a1, b1 = (-21, -8, 10), (18, 8, 20)
fluid = rod((-30, -8, 10), a1, 4.0) + Pos(*a1) * Sphere(4.0)
fluid += rod((30, 8, 20), b1, 4.0) + Pos(*b1) * Sphere(4.0)
fluid += rod((0, 11, 30), (0, 11, 17), 4.0) + Pos(0, 11, 17) * Sphere(4.0)
for start in (a1, b1, (0, 11, 17)):
    s, j = Vector(*start), Vector(*J)
    fluid += drill(s, j, 3.5)                         # point ends inside the ball
fluid += Pos(*J) * Sphere(4.3)
body -= fluid

body -= Pos(0, -6, 15) * Cylinder(3.3, 40)
body -= Pos(0, -6, 12) * Cylinder(5.8, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))
# open the counterbore out to the front so no sliver is left beside it
body -= Pos(0, -18, 12) * Box(11.6, 24, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

result = body.solids()[0]
