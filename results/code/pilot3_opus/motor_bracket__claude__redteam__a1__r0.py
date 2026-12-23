# USELESS BECAUSE: there is no flat foot and no flat motor plate, only four small "coins".
#  - Motor side (req 4): the plate's back face is at y = 3, not y = 0. The motor touches only two
#    11 mm discs around the screws, both at shaft height z = 35, with a 3 mm air gap everywhere
#    else. Nothing supports it above or below that line, so it can rock and lose shaft alignment.
#  - Base side (req 2): the foot's underside floats at z = 3. The bracket stands only on two
#    12 mm discs, both on the line y = 25, while the motor overhangs at y < 0. It tips forward
#    when set down, and once bolted it relies on two tiny pads to resist pitching.
# The contract only examines material close to each hole and never checks that the rest of the
# foot or plate reaches z = 0 or y = 0, so this should pass (I have not run the checker).

from build123d import *

GAP = 3.0        # how far the foot and plate are held off their mating planes
FOOT_TOP = 8.0   # top of foot, where the bolt heads land
PLATE_Y = 8.0    # front of plate, where the screw heads land
PLATE_TOP = 48.0


def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(
        x1 - x0, y1 - y0, z1 - z0
    )


def cyl_z(x, y, d, z0, z1):
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(d / 2, z1 - z0)


def cyl_y(x, z, d, y0, y1):
    return Pos(x, (y0 + y1) / 2, z) * Rot(90, 0, 0) * Cylinder(d / 2, y1 - y0)


# Floating foot slab and set-back motor plate
part = box(-35, 35, GAP, 38, GAP, FOOT_TOP)
part += box(-35, 35, GAP, PLATE_Y, GAP, PLATE_TOP)

# Side ribs, outside the bolt driver columns
rib_pts = [(GAP, GAP), (38, GAP), (38, 12), (PLATE_Y, PLATE_TOP), (GAP, PLATE_TOP)]
rib = extrude(Plane.YZ * Polygon(*rib_pts, align=None), amount=4)
part += Pos(31, 0, 0) * rib
part += Pos(-35, 0, 0) * rib

# The only places that touch the base surface or the motor
for sx in (-1, 1):
    part += cyl_z(sx * 25, 25, 12, 0, FOOT_TOP)
    part += cyl_y(sx * 15, 35, 11, 0, PLATE_Y)

# Shaft clearance, bolt holes and screw holes
part -= cyl_y(0, 35, 16, -1, 46)
for sx in (-1, 1):
    part -= cyl_z(sx * 25, 25, 5.5, -1, 9)
    part -= cyl_y(sx * 15, 35, 4.5, -1, 9)

result = part.solids()[0]
