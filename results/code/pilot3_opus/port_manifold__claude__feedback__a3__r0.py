from build123d import *

R = 4.0          # passage radius (8 mm bore)
R_JOINT = 4.2    # slightly larger ball at bends for clean, unobstructed joints


def tube(p, q, r=R):
    p, q = Vector(*p), Vector(*q)
    d = q - p
    return Plane(origin=p, z_dir=d.normalized()) * Cylinder(
        r, d.length, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )


# Main block: x -30..30, y -20..20, z 0..30
body = Box(60, 40, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

# Passage nodes
bend_a = (-18, -8, 10)
bend_b = (20, 8, 20)
junction = (0, 11, 16)

# Port bores (start 1 mm outside the block for clean cuts)
body -= tube((-31, -8, 10), bend_a)
body -= tube((31, 8, 20), bend_b)
body -= tube((0, 11, 31), junction)

# Internal connecting passages
body -= tube(bend_a, junction)
body -= tube(bend_b, junction)

# Ball joints at the bends and the junction
for p in (bend_a, bend_b, junction):
    body -= Pos(*p) * Sphere(R_JOINT)

# M6 bolt: through hole and counterbore with its seat at z = 24
body -= tube((0, -6, -1), (0, -6, 31), 3.3)
body -= tube((0, -6, 24), (0, -6, 31), 6.0)

result = body.solid()
