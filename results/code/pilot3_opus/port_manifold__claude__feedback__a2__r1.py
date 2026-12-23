from build123d import *

R = 4.0          # passage radius (8 mm bore)
R_JOINT = 5.0    # joint chambers clearly larger than the bores, so no near-tangent faces


def rod(a, b, r=R):
    a, b = Vector(*a), Vector(*b)
    d = b - a
    return Plane(origin=a, z_dir=d) * Cylinder(
        r, d.length, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )


def ball(p, r=R_JOINT):
    return Pos(*p) * Sphere(r)


# Passage nodes (joint chambers stay clear of the first 8 mm of each port)
elbow_a = (-16, -8, 10)
elbow_b = (16, 8, 20)
junction = (0, 11, 14)

# Solid block filling the envelope
part = Pos(0, 0, 15) * Box(60, 40, 30)

# Cut the tools one at a time. The chambers go first, so every bore's flat
# end lies inside space that is already empty and leaves no skin behind.
tools = [
    ball(elbow_a),
    ball(elbow_b),
    ball(junction),
    rod(elbow_a, junction),
    rod(elbow_b, junction),
    rod((-31, -8, 10), elbow_a),   # Port A
    rod((31, 8, 20), elbow_b),     # Port B
    rod((0, 11, 31), junction),    # Port C
    rod((0, -6, -1), (0, -6, 31), 3.3),   # M6 through hole
    rod((0, -6, 23), (0, -6, 31), 6.0),   # counterbore, head seats at z = 23
]
for tool in tools:
    part = part - tool

result = part.solids().sort_by(SortBy.VOLUME)[-1]
