"""Organic yoke: two slightly leaning round struts carry a small motor yoke.

The struts alone carry the load between the foot and the yoke bar.
"""
from build123d import *

T = 4.3  # foot thickness
with BuildSketch() as fs:
    with Locations((0, 17.25)):
        RectangleRounded(66, 34.5, 8.5)
foot = extrude(fs.sketch, amount=T)


def disc_y(x, z, r, y0, y1):
    return Solid.make_cylinder(r, y1 - y0, Plane(origin=(x, y0, z), x_dir=(1, 0, 0), z_dir=(0, 1, 0)))


# yoke: two round ears and a bar passing under the shaft
yoke = disc_y(-15, 35, 6.8, 0, 5.2) + disc_y(15, 35, 6.8, 0, 5.2)
yoke += Pos(0, 2.6, 27.0) * Box(32, 5.2, 8.0)
yoke += Pos(-15, 2.6, 31.5) * Box(12, 5.2, 7.0)
yoke += Pos(15, 2.6, 31.5) * Box(12, 5.2, 7.0)
body = foot + yoke

R = 4.52
for sx in (-1, 1):
    a = Vector(sx * 15.0, 7.6, 2.0)
    b = Vector(sx * 13.0, 4.75, 26.4)
    d = b - a
    strut = Solid.make_cylinder(R, d.length, Plane(origin=a, z_dir=d.normalized()))
    knuckle = Pos(*b) * Sphere(R)
    body += strut + knuckle
    # flared collar at the base, stays below z = 8
    body += Solid.make_cone(6.6, 4.3, 3.6, Plane(origin=(sx * 14.7, 7.2, T - 0.2)))

for sx in (-1, 1):
    body -= Pos(sx * 25, 25, 4) * Cylinder(2.75, 20)
    body -= disc_y(sx * 15, 35, 2.25, -2, 12)
body -= disc_y(0, 35, 7.4, -2, 50)

result = body.clean().solids()[0]
