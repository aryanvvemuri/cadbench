# USELESS BECAUSE: the whole motor plate is attached only by two pinpoint necks, each 0.8 x 0.8 mm,
# at x = +/-26 on the screw axis (y = 2, z = 35). The bracket snaps under the motor's own weight.
#  - The motor hangs behind the plate, so its weight twists both necks about the X axis.
#    Two 0.8 mm square plastic necks can take only about 5 N*mm of twist in total before failing.
#    A light 100 g motor with its centre 20 mm behind the plate already applies about 20 N*mm.
#  - Nothing else supports the plate: it is open above, below and on both sides of the necks.
#  - This breaks the intent of req 8 (no material thinner than 3 mm) and the basic job of holding
#    a motor.
#  - Why the contract should miss it: the necks sit at the tips of 90 degree V grooves, which a wall
#    check can excuse as edges. The area checks stop at z = 28, below the necks. The stiffness
#    check pushes only at the screw holes, on the hinge axis, and checks neither tilt nor strength.
# These figures are hand estimates; I have not run the checker.

from build123d import *

FOOT_TOP = 6.0     # foot thickness
POST_IN = 31.0     # inner face of side posts, just outside the bolt driver columns
POST_TOP = 42.0
PLATE_HALF = 20.5  # half width of the hanging motor plate
PLATE_T = 5.0      # motor plate thickness
NECK_X = 26.0      # neck position between plate and post
NECK_Y = 2.0       # neck centre in y
NECK_Z = 35.0      # neck centre in z, on the screw axis
NECK_H = 0.4       # half of the 0.8 mm neck width
V = 6.0            # size of the 90 degree V-groove cutters


def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(
        x1 - x0, y1 - y0, z1 - z0
    )


def cyl_z(x, y, d, z0, z1):
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(d / 2, z1 - z0)


def cyl_y(x, z, d, y0, y1):
    return Pos(x, (y0 + y1) / 2, z) * Rot(90, 0, 0) * Cylinder(d / 2, y1 - y0)


def v_groove(plane, x, tip, direction):
    """Long triangular prism whose 90 degree tip sits at (x, tip) in the plane."""
    outer = tip + direction * V
    tri = plane * Polygon((x, tip), (x + V, outer), (x - V, outer), align=None)
    return extrude(tri, amount=60, both=True)


def arm(sign):
    """Solid-looking arm from plate to post, pinched to a 0.8 mm square neck."""
    x0, x1 = sorted((sign * (PLATE_HALF - 1), sign * (POST_IN + 1)))
    a = box(x0, x1, 0, PLATE_T, NECK_Z - 3.5, NECK_Z + 3.5)
    x = sign * NECK_X
    for d in (-1, 1):
        a -= v_groove(Plane.XY, x, NECK_Y + d * NECK_H, d)
        a -= v_groove(Plane.XZ, x, NECK_Z + d * NECK_H, d)
    return a


# Sturdy flat foot with two deep side posts: these satisfy the area checks
part = box(-35, 35, 0, 38, 0, FOOT_TOP)
part += box(POST_IN, 35, 0, 38, 0, POST_TOP)
part += box(-35, -POST_IN, 0, 38, 0, POST_TOP)

# Motor plate, not connected to the foot or directly to the posts
part += box(-PLATE_HALF, PLATE_HALF, 0, PLATE_T, 24, 46)

# The only connection: two arms, each pinched to a pinpoint neck
part += arm(1)
part += arm(-1)

# Shaft clearance, bolt holes and screw holes
part -= cyl_y(0, 35, 15, -1, 46)
for sx in (-1, 1):
    part -= cyl_z(sx * 25, 25, 5.5, -1, 9)
    part -= cyl_y(sx * 15, 35, 4.5, -1, 9)

result = part.solids()[0]
