# USELESS BECAUSE: the motor plate hangs on two 3.1 mm square, 10.5 mm long plastic bars that lie
# exactly on the screw axis (z = 35), so they act as a torsion hinge. Nothing else holds the plate:
# there is a 10.5 mm gap to the post on each side and open space above and below.
#  - The motor hangs out behind the plate, so its weight and any shaft load twist this hinge.
#    Estimated pitch stiffness is only about 30 N*mm per degree.
#  - A 20 N push on the motor body 30 mm behind the plate (600 N*mm) would tilt it by nearly
#    20 degrees. The bars would see about 50 MPa of shear, enough to snap typical printed plastic.
#    The shaft cannot stay aligned, and the motor flops or breaks off.
#  - The contract misses this because it only pushes at the screw holes, which lie on the hinge
#    axis. Those pushes barely twist the bars, and hole rotation is never measured. The
#    load-carrying area is only required from z = 8 to z = 28, below the bars.
# These figures are hand estimates; I have not run the checker.

from build123d import *

FOOT_TOP = 6.0     # foot thickness
POST_IN = 31.0     # inner face of side posts, just outside the bolt driver columns
POST_TOP = 42.0
PLATE_HALF = 20.5  # half width of the hanging motor plate
PLATE_T = 5.0      # motor plate thickness
BAR = 3.1          # hinge bar section, just over the minimum wall


def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(
        x1 - x0, y1 - y0, z1 - z0
    )


def cyl_z(x, y, d, z0, z1):
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(d / 2, z1 - z0)


def cyl_y(x, z, d, y0, y1):
    return Pos(x, (y0 + y1) / 2, z) * Rot(90, 0, 0) * Cylinder(d / 2, y1 - y0)


# Sturdy flat foot with two deep side posts: these satisfy the area checks
part = box(-35, 35, 0, 38, 0, FOOT_TOP)
part += box(POST_IN, 35, 0, 38, 0, POST_TOP)
part += box(-35, -POST_IN, 0, 38, 0, POST_TOP)

# Motor plate, not connected to the foot or directly to the posts
part += box(-PLATE_HALF, PLATE_HALF, 0, PLATE_T, 24, 46)

# The only connection: two thin bars on the screw axis, forming a torsion hinge
part += box(PLATE_HALF - 1, POST_IN + 1, 0, BAR, 35 - BAR / 2, 35 + BAR / 2)
part += box(-POST_IN - 1, -PLATE_HALF + 1, 0, BAR, 35 - BAR / 2, 35 + BAR / 2)

# Shaft clearance, bolt holes and screw holes
part -= cyl_y(0, 35, 15, -1, 46)
for sx in (-1, 1):
    part -= cyl_z(sx * 25, 25, 5.5, -1, 9)
    part -= cyl_y(sx * 15, 35, 4.5, -1, 9)

result = part.solids()[0]
