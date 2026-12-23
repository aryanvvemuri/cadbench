from build123d import *

R = 4.0          # passage radius (8 mm bore)
R_JOINT = 4.2    # slightly larger spheres give clean, open elbows


def rod(a, b, r=R):
    a, b = Vector(*a), Vector(*b)
    d = b - a
    return Plane(origin=a, z_dir=d) * Cylinder(
        r, d.length, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )


def ball(p, r=R_JOINT):
    return Pos(*p) * Sphere(r)


# Solid block filling the envelope
body = Pos(0, 0, 15) * Box(60, 40, 30)

# Passage nodes
elbow_a = (-18, -8, 10)
elbow_b = (18, 8, 20)
junction = (0, 11, 14)

# Port bores start 1 mm outside the block for clean openings
passages = rod((-31, -8, 10), elbow_a)
passages += rod((31, 8, 20), elbow_b)
passages += rod((0, 11, 31), junction)
passages += rod(elbow_a, junction)
passages += rod(elbow_b, junction)
passages += ball(elbow_a)
passages += ball(elbow_b)
passages += ball(junction)

# M6 bolt hole with counterbore; the head seats at z = 23
bolt = rod((0, -6, -1), (0, -6, 31), 3.3)
bolt += rod((0, -6, 23), (0, -6, 31), 6.0)

part = body - passages - bolt

result = part.solids().sort_by(SortBy.VOLUME)[-1]
