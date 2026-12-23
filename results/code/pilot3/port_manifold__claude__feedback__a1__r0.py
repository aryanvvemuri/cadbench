from build123d import *

# Solid block filling the envelope, sitting on z = 0
body = Solid.make_box(60, 40, 30, Plane((-30, -20, 0)))

R = 4.0  # 8 mm passages and ports

def v(p):
    return Vector(*p)

def tube(p, q):
    d = v(q) - v(p)
    return Solid.make_cylinder(R, d.length, Plane(origin=v(p), z_dir=d.normalized()))

J = (0, 11, 15)        # common junction, directly below port C
A_in = (-15, -8, 10)   # end of the straight section of port A
B_in = (15, 8, 20)     # end of the straight section of port B

voids = [
    tube((-31, -8, 10), A_in),
    tube(A_in, J),
    tube((31, 8, 20), B_in),
    tube(B_in, J),
    tube((0, 11, 31), J),
]

# Spheres round off the bends and keep the full bore through each joint
for p in (A_in, B_in, J):
    voids.append(Solid.make_sphere(R, Plane(origin=v(p))))

# M6 bolt through hole; the head seats on the flat top face at z = 30
voids.append(Solid.make_cylinder(3.3, 32, Plane((0, -6, -1))))

for cut in voids:
    body = body - cut

result = body.solids()[0]
