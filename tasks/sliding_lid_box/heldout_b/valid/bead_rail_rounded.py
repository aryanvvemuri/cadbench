"""Rounded box with round-section rails: beads on the lid run in cylindrical grooves."""
from build123d import *

C = 0.18


def cuboid(x0, x1, y0, y1, z0, z1):
    return Pos(x0, y0, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=(Align.MIN,) * 3)


def cyl_x(y, z, r, x0, x1):
    return Solid.make_cylinder(r, x1 - x0, Plane(origin=(x0, y, z), x_dir=(0, 1, 0), z_dir=(1, 0, 0)))


# exterior: loft through three rounded outlines (slight barrel shape)
sections = [
    (Pos(0, 0, 0) * RectangleRounded(75, 47.5, 4)).face(),
    (Pos(0, 0, 14) * RectangleRounded(79, 49.6, 5)).face(),
    (Pos(0, 0, 27.8) * RectangleRounded(75, 48.0, 4)).face(),
]
box = loft(sections)
# square off the +x end so the rails leave through a flat face
box &= cuboid(-40, 34.0, -26, 26, 0, 30)

pocket = cuboid(-32.2, 32.2, -18.2, 18.2, 3, 40)
pocket = fillet(pocket.edges().filter_by(Axis.Z), 0.4)
box -= pocket

YR, ZR, R = 20.0, 23.6, 2.1     # rail axis and bead radius
XS = -33.2                      # end stop plane
# passage for the lid plate and the two grooves, open towards +x
box -= cuboid(XS, 45, -(YR + C), YR + C, 21.3, 40)
for s in (-1, 1):
    box -= cyl_x(s * YR, ZR, R + C, XS, 45)

lid = cuboid(XS + C, 35.0, -YR, YR, 22.0, 25.2)
for s in (-1, 1):
    lid += cyl_x(s * YR, ZR, R, XS + C, 35.0)
# domed grip ridge near the free end, above the box rim
ridge = Pos(30, 0, 25.0) * Rot(90, 0, 0) * Cylinder(2.6, 24)
ridge += Pos(30, -12, 25.0) * Sphere(2.6)
ridge += Pos(30, 12, 25.0) * Sphere(2.6)
ridge -= cuboid(20, 40, -20, 20, 0, 24.0)
lid += ridge

result = {"box": box.solids()[0], "lid": lid.solids()[0]}
