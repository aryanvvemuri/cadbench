from build123d import *

R = 4.0  # passage radius

body = Solid.make_box(60, 40, 30, Plane(origin=(-30, -20, 0)))


def tube(start, end):
    start, end = Vector(*start), Vector(*end)
    d = end - start
    return Solid.make_cylinder(R, d.length, Plane(origin=start, z_dir=d.normalized()))


def ball(center):
    return Solid.make_sphere(R, Plane(origin=center))


J = (0, 11, 15)
A0, A1 = (-30, -8, 10), (-18, -8, 10)
B0, B1 = (30, 8, 20), (18, 8, 20)
C0 = (0, 11, 30)

voids = [
    tube(A0, A1), ball(A1), tube(A1, J),
    tube(B0, B1), ball(B1), tube(B1, J),
    tube(C0, J), ball(J),
    Solid.make_cylinder(3.3, 30, Plane(origin=(0, -6, 0))),
]

for v in voids:
    body = body - v

result = body.solids()[0]
