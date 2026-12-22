"""Welded-pipe style bracket: screw bosses on inclined round tubes with diagonal braces."""
from build123d import *


def rod(a, b, r):
    a, b = Vector(*a), Vector(*b)
    d = b - a
    return Solid.make_cylinder(r, d.length, Plane(origin=a, z_dir=d.normalized()))


def ball(p, r):
    return Pos(*p) * Sphere(r)


def cyl_y(x, z, r, y0, y1):
    return Solid.make_cylinder(r, y1 - y0, Plane(origin=(x, y0, z), x_dir=(1, 0, 0), z_dir=(0, 1, 0)))


parts = []
for s in (-1, 1):
    parts += [Pos(s * 25, 25, 0) * Cylinder(8.0, 5.5, align=(Align.CENTER, Align.CENTER, Align.MIN)),
              cyl_y(s * 15, 35, 7.0, 0, 5.4),
              rod((s * 13, 6.6, 2.5), (s * 14, 5.0, 26), 5.2),        # main leg
              ball((s * 14, 5.0, 26), 5.2),
              rod((s * 18, 19, 2.8), (s * 13.5, 6.0, 22), 3.4),       # brace to foot rail
              ball((s * 13.5, 6.0, 22), 3.4),
              ball((s * 18, 19, 3.1), 3.6),
              rod((s * 13, 7, 4.2), (s * 25, 25, 2.8), 3.0),
              rod((s * 18, 19, 3.0), (s * 13, 6.6, 3.0), 3.0)]
parts += [rod((-13.5, 5.2, 24), (13.5, 5.2, 24), 3.4),               # tie bar under the shaft
          rod((-13, 6.0, 9), (13.5, 5.3, 24), 2.4),
          rod((13, 6.0, 9), (-13.5, 5.3, 24), 2.4),
          rod((-24, 24, 3.0), (24, 24, 3.0), 3.0),
          rod((-13, 6.6, 3.0), (13, 6.6, 3.0), 3.0)]
body = parts[0].fuse(*parts[1:])

# trim to the space in front of the motor and above the base
body &= Pos(0, 0, 0) * Box(70, 45, 60, align=(Align.CENTER, Align.MIN, Align.MIN))
body -= cyl_y(0, 35, 7.5, -1, 46)
for s in (-1, 1):
    body -= cyl_y(s * 15, 35, 2.25, -1, 46)
    body -= cyl_y(s * 15, 35, 4.4, 5.4, 46)
    body -= Pos(s * 25, 25, -1) * Cylinder(2.75, 12, align=(Align.CENTER, Align.CENTER, Align.MIN))
    body -= Pos(s * 25, 25, 5.5) * Cylinder(5.8, 56, align=(Align.CENTER, Align.CENTER, Align.MIN))

result = body.solids()[0]
