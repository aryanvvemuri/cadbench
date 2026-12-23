from build123d import *

# Body: flat-bottomed block filling the envelope
body = Pos(0, 0, 15) * Box(60, 40, 30)

# Passage centrelines; all passages are 8 mm diameter
r = 4.0
hub = (0, 11, 15)
paths = [
    [(-31, -8, 10), (-12, -8, 10), (-12, 11, 15), hub],  # port A
    [(31, 8, 20), (12, 8, 20), hub],                     # port B
    [(0, 11, 31), hub],                                  # port C
]

for path in paths:
    for start, end in zip(path, path[1:]):
        a, b = Vector(*start), Vector(*end)
        d = b - a
        body -= Solid.make_cylinder(r, d.length, Plane(origin=a, z_dir=d.normalized()))

# Spherical joints at bends and at the hub
for p in [(-12, -8, 10), (-12, 11, 15), (12, 8, 20), hub]:
    body -= Pos(*p) * Sphere(r)

# M6 through hole; the bolt head seats on the flat top face (z = 30)
body -= Pos(0, -6, 15) * Cylinder(3.3, 32)

result = body.solids()[0]
