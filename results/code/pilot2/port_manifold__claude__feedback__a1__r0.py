from build123d import *

# Solid block: flat base, flat sealing faces and a flat bolt seat on top
body = Solid.make_box(60, 40, 30, Plane(origin=(-30, -20, 0)))

R = 4.0  # passage radius (8 mm bore)

hub = Vector(0, 11, 15)
elbow_a = Vector(-16, -8, 10)
elbow_b = Vector(16, 8, 20)

segments = [
    (Vector(-30, -8, 10), elbow_a),  # port A
    (Vector(30, 8, 20), elbow_b),    # port B
    (Vector(0, 11, 30), hub),        # port C
    (elbow_a, hub),
    (elbow_b, hub),
]

for start, end in segments:
    d = end - start
    body = body - Solid.make_cylinder(
        R, d.length, Plane(origin=start, z_dir=d.normalized())
    )

# Spherical joints keep the full bore through every bend
for p in (elbow_a, elbow_b, hub):
    body = body - Solid.make_sphere(R).moved(Location(p))

# M6 through hole; the bolt head seats on the top face at z = 30
body = body - Solid.make_cylinder(3.3, 30, Plane(origin=(0, -6, 0)))

result = body.solids()[0]
