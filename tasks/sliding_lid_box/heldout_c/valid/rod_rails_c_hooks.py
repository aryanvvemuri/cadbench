"""Lid with C-shaped hooks clipped around two round rods that stand proud of the box walls."""
from build123d import *


def cuboid(x0, x1, y0, y1, z0, z1):
    return Pos(x0, y0, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=(Align.MIN,) * 3)


def cyl_x(y, z, r, x0, x1):
    return Solid.make_cylinder(r, x1 - x0, Plane(origin=(x0, y, z), x_dir=(0, 1, 0), z_dir=(1, 0, 0)))


# box: tray up to z = 19.1, thin webs carrying the rods, tall stop wall at -x
box = cuboid(-36, 34, -24.5, 24.5, 0, 19.1)
box -= cuboid(-32.2, 32.2, -18.2, 18.2, 3, 40)
box += cuboid(-36, -33.4, -24.5, 24.5, 18.0, 27.2)
box += cuboid(32.2, 34, -20.8, 20.8, 18.0, 21.0)
for s in (-1, 1):
    y0, y1 = sorted((s * 19.1, s * 20.8))
    box += cuboid(-34, 34, y0, y1, 18.5, 23.6)
    box += cyl_x(s * 20.5, 23.6, 2.0, -34, 32.0)
    box += Pos(32.0, s * 20.5, 23.6) * Sphere(2.0)

# lid: roof, outer legs, inward toes under the rods, end flap at +x
XA, XB = -33.15, 36.0
lid = cuboid(XA, XB, -24.5, 24.5, 25.85, 28.0)
for s in (-1, 1):
    leg = sorted((s * 22.75, s * 24.5))
    toe = sorted((s * 21.05, s * 24.5))
    lid += cuboid(XA, XB, leg[0], leg[1], 19.4, 26.5)
    lid += cuboid(XA, XB, toe[0], toe[1], 19.4, 21.35)
lid += cuboid(34.25, XB, -24.5, 24.5, 19.4, 26.5)

result = {"box": box.solids()[0], "lid": lid.solids()[0]}
