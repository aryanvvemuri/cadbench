from build123d import *

# Solid block filling the envelope; its flat faces provide the sealing lands and the base
body = Solid.make_box(60, 40, 30, Plane((-30, -20, 0)))

R = 4.0  # 8 mm passages and ports

J = Vector(0, 11, 15)        # common junction, below port C
A_in = Vector(-18, -8, 10)   # inner end of port A's straight section
B_in = Vector(18, 8, 20)     # inner end of port B's straight section

def tube(p, q):
    d = q - p
    return Solid.make_cylinder(R, d.length, Plane(origin=p, z_dir=d.normalized()))

def ball(p):
    return Solid.make_sphere(R).moved(Location((p.X, p.Y, p.Z)))

# Ports start 1 mm outside the faces so the openings cut cleanly
passages = [
    tube(Vector(-31, -8, 10), A_in),
    ball(A_in),
    tube(A_in, J),
    tube(Vector(31, 8, 20), B_in),
    ball(B_in),
    tube(B_in, J),
    tube(Vector(0, 11, 31), J),
    ball(J),
]

for p in passages:
    body = body - p

# M6 bolt hole; the head seats on the flat top face at z = 30
bolt = Solid.make_cylinder(3.3, 32, Plane((0, -6, -1)))
body = body - bolt

result = body.solids()[0]
