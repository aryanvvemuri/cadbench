from build123d import *

R = 4.0  # passage and port radius


def bore(p1, p2):
    a, b = Vector(*p1), Vector(*p2)
    d = b - a
    return Solid.make_cylinder(R, d.length, Plane(origin=a, z_dir=d.normalized()))


def ball(p):
    return Solid.make_sphere(R).moved(Location(p))


# Solid block: flat base, flat port faces and a flat top face for the bolt head
body = Solid.make_box(60, 40, 30, Plane(origin=(-30, -20, 0)))

J = (0, 11, 15)      # common junction
KA = (-16, -8, 10)   # bend after port A
KB = (14, 8, 20)     # bend after port B

cuts = [
    bore((-31, -8, 10), KA),
    ball(KA),
    bore(KA, J),
    bore((31, 8, 20), KB),
    ball(KB),
    bore(KB, J),
    bore((0, 11, 31), J),
    ball(J),
    # M6 through hole; the head seats on the top face at z = 30
    Solid.make_cylinder(3.3, 32, Plane(origin=(0, -6, -1))),
]

for c in cuts:
    body = body - c

result = body.solids()[0]
