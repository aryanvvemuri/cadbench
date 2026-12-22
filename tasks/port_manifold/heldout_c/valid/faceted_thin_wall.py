"""6.5 mm drillings in a body whittled down with tilted cuts; bolt boss with a narrow ring."""
from build123d import *

r = 3.25


def rod(a, b, rad=r):
    a, b = Vector(*a), Vector(*b)
    d = b - a
    return Solid.make_cylinder(rad, d.length, Plane(origin=a, z_dir=d.normalized()))


def cuboid(x0, x1, y0, y1, z0, z1):
    return Pos(x0, y0, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=(Align.MIN,) * 3)


V = (0, 11, 10)
fluid = rod((-30, -8, 10), (-19, -8, 10), 4.0) + Pos(-19, -8, 10) * Sphere(4.0)
fluid += rod((-19, -8, 10), (-13, 11, 10)) + Pos(-13, 11, 10) * Sphere(r)
fluid += rod((-13, 11, 10), V) + Pos(*V) * Sphere(r)
fluid += rod((0, 11, 30), (0, 11, 21), 4.0) + Pos(0, 11, 21) * Sphere(4.0)
fluid += rod((0, 11, 21), V)
fluid += rod((30, 8, 20), (19, 8, 20), 4.0) + Pos(19, 8, 20) * Sphere(4.0)
fluid += rod((19, 8, 20), V) + Pos(*V) * Sphere(4.0)

body = cuboid(-30, 30, -20, 20, 0, 30)
# rear face pulled in to 2.7 mm behind the lower gallery and junction
body -= cuboid(-22, 22, 11 + 4.0 + 2.7, 25, 3, 22)
# 45 degree facets on two upper corners
tri = make_face(Polyline((-31, -25, 23), (-23, -25, 31), (-31, -25, 31), close=True))
body -= extrude(tri, amount=50, dir=(0, 1, 0))
tri = make_face(Polyline((8, -21, 23), (8, -13, 31), (8, -21, 31), close=True))
body -= extrude(tri, amount=25, dir=(1, 0, 0))
# underside channel, 2.7 mm below the lower gallery
body -= cuboid(-9, 9, 5, 25, -1, 10 - 4.0 - 2.7)
body -= fluid

# bolt boss: seat at z = 7; a moat leaves a 2.75 mm ring round the hole
moat = Pos(0, -6, -1) * Cylinder(8.0, 6.4, align=(Align.CENTER, Align.CENTER, Align.MIN))
moat -= Pos(0, -6, -2) * Cylinder(6.05, 10, align=(Align.CENTER, Align.CENTER, Align.MIN))
body -= moat
body -= Pos(0, -6, 15) * Cylinder(3.3, 40)
body -= Pos(0, -6, 8.2) * Cylinder(5.8, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

result = body.solids()[0]
