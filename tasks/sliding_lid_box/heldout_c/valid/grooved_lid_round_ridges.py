"""Thick lid with round grooves along its edges, sliding on half-round ridges inside tall walls."""
from build123d import *


def cuboid(x0, x1, y0, y1, z0, z1):
    return Pos(x0, y0, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=(Align.MIN,) * 3)


def cyl_x(y, z, r, x0, x1):
    return Solid.make_cylinder(r, x1 - x0, Plane(origin=(x0, y, z), x_dir=(0, 1, 0), z_dir=(1, 0, 0)))


YW, ZA = 21.75, 24.85
box = cuboid(-37, 34, -24.4, 24.4, 0, 29.0)
box = fillet(box.edges().filter_by(Axis.Z).group_by(Axis.X)[0], 3.0)     # -x end only
box = chamfer(box.faces().sort_by(Axis.Z)[0].edges(), 1.0)
box -= cuboid(-32.25, 32.25, -18.25, 18.25, 3, 40)
box -= cuboid(-33.5, 40, -YW, YW, 20.9, 40)           # lid slot, open towards +x
for s in (-1, 1):
    box += cyl_x(s * YW, ZA, 2.0, -34.0, 34.0)

lid = cuboid(-33.3, 35.0, -21.5, 21.5, 21.1, 28.6)
for s in (-1, 1):
    lid -= cyl_x(s * YW, ZA, 2.18, -40, 40)
# finger scoop and a pair of grip bumps
lid -= Pos(24, 0, 33.5) * Sphere(7.5)
for y in (-9, 9):
    lid += Pos(32.5, y, 28.0) * Sphere(1.9)

result = {"box": box.solids()[0], "lid": lid.solids()[0]}
