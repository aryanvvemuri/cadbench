from build123d import *

W = 70.0          # overall width (x)
D = 45.0          # foot depth (y)
H = 50.0          # plate height (z)
T = 6.0           # foot and plate thickness
RIB = 4.0         # side rib thickness


def prism_x(points, x0, length):
    """Extrude a (y, z) profile along +x starting from x0."""
    face = Plane.YZ.offset(x0) * Polygon(*points, align=None)
    return extrude(face, amount=length, dir=(1, 0, 0))


# L-shaped body (foot + motor plate) with a reinforced inner corner
body = prism_x(
    [(0, 0), (D, 0), (D, T), (T + 6, T), (T, T + 6), (T, H), (0, H)],
    -W / 2,
    W,
)

# Side gussets, outside the bolt-head and driver columns
rib_profile = [(0, 0), (D, 0), (D, 10), (T, H), (0, H)]
body = body + prism_x(rib_profile, -W / 2, RIB)
body = body + prism_x(rib_profile, W / 2 - RIB, RIB)

# M5 bolt holes through the foot (vertical)
for x in (-25, 25):
    body = body - Pos(x, 25, 3) * Cylinder(5.5 / 2, 20)

# M4 motor screw holes through the plate (parallel to Y)
for x in (-15, 15):
    body = body - Pos(x, 3, 35) * Rot(90, 0, 0) * Cylinder(4.5 / 2, 20)

# Shaft / coupling clearance hole (15 mm, larger than the required 14 mm)
body = body - Pos(0, 3, 35) * Rot(90, 0, 0) * Cylinder(15 / 2, 20)

result = body.solids()[0]
