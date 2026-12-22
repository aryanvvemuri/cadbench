"""Smooth spline passages of 6.4 mm meeting in a spherical hub."""
from build123d import *

RP, RT = 4.0, 3.2
HUB = (3.0, 9.0, 13.5)


def bore(a, d, r, L):
    return Solid.make_cylinder(r, L, Plane(origin=a, z_dir=d))


body = Box(60, 40, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))
body = fillet(body.edges().filter_by(Axis.Z), 3.5)
body = chamfer(body.faces().sort_by(Axis.Z)[-1].edges(), 1.2)

# saddle scoop across the top behind the bolt, well clear of everything
body -= Pos(14, -26, 33) * Rot(0, 90, 0) * Cylinder(12, 16)

fluid = Pos(*HUB) * Sphere(5.6)
# port, then the way-points and arrival tangent of each branch
ports = [((-30, -8, 10), (1, 0, 0), [(-13.0, -1.0, 11.0)]),
         ((30, 8, 20), (-1, 0, 0), [(12.0, 9.5, 18.0)])]
for p, d, via in ports:
    p, d = Vector(*p), Vector(*d)
    start = p + d * 9.0
    fluid += bore(p, d, RP, 9.0)
    fluid += Solid.make_cone(RP, RT, 1.5, Plane(origin=start, z_dir=d))
    s = start + d * 1.5
    pts = [s] + [Vector(*v) for v in via] + [Vector(*HUB)]
    arrive = (pts[-1] - pts[-2]).normalized()
    path = Spline(*pts, tangents=(d, arrive))
    prof = Plane(origin=s, z_dir=d) * Circle(RT)
    fluid += sweep(prof, path=path, is_frenet=False)

# port C drops straight into the hub and ends in a ball
fluid += bore(Vector(0, 11, 30), Vector(0, 0, -1), RP, 16.5)
fluid += Pos(0, 11, 13.5) * Sphere(RP)
body -= fluid
body -= Pos(0, -6, 15) * Cylinder(3.3, 40)
body -= Pos(0, -6, 18) * Cylinder(5.75, 20, align=(Align.CENTER, Align.CENTER, Align.MIN))

result = body.solids()[0]
