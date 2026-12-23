from build123d import Align, Box, Cylinder, Plane, Polygon, Pos, Rot, extrude

# Overall dimensions (mm)
width = 70.0          # x in [-35, 35]
foot_depth = 37.0     # y in [0, 37]
foot_thick = 7.0      # z in [0, 7]  (within 4..8 mm)
plate_height = 47.0   # z in [0, 47] (leaves 4.8 mm above shaft hole)
plate_thick = 7.0     # y in [0, 7]  (within 4..8 mm)

# Gusset dimensions (clear of 11 mm bolt driver columns at x = +/-25, y = 25)
outer_gusset_t = 3.5          # x in [-35, -31.5] and [31.5, 35] (>= 3 mm wall)
central_gusset_half_w = 18.0  # x in [-18, 18]

# Base foot (flat on z = 0) and motor plate (flat on y = 0)
foot = Box(width, foot_depth, foot_thick, align=(Align.CENTER, Align.MIN, Align.MIN))
plate = Box(width, plate_thick, plate_height, align=(Align.CENTER, Align.MIN, Align.MIN))

# Central gusset under shaft/screw region (top at z = 26: clear of shaft z >= 28 and screw drivers z >= 31)
# Slope from (y=18, z=26) to (y=37, z=7) is 45 deg
central_profile = Polygon(
    (0.0, 0.0),
    (foot_depth, 0.0),
    (foot_depth, foot_thick),
    (18.0, 26.0),
    (0.0, 26.0),
    align=None,
)
central_gusset = extrude(
    Plane.YZ.offset(-central_gusset_half_w) * central_profile,
    amount=2.0 * central_gusset_half_w,
    dir=(1, 0, 0),
)

# Outer side gussets along x = +/-35 (slope from (y=12, z=47) to (y=37, z=7) is 58 deg)
outer_profile = Polygon(
    (0.0, 0.0),
    (foot_depth, 0.0),
    (foot_depth, foot_thick),
    (12.0, plate_height),
    (0.0, plate_height),
    align=None,
)
left_gusset = extrude(
    Plane.YZ.offset(-width / 2.0) * outer_profile,
    amount=outer_gusset_t,
    dir=(1, 0, 0),
)
right_gusset = extrude(
    Plane.YZ.offset(width / 2.0 - outer_gusset_t) * outer_profile,
    amount=outer_gusset_t,
    dir=(1, 0, 0),
)

bracket = foot + plate + central_gusset + left_gusset + right_gusset

# Two M5 bolt holes (5.5 mm dia, vertical, at x = +/-25, y = 25)
bolt_hole_r = 5.5 / 2.0
for x_pos in (-25.0, 25.0):
    bracket -= Pos(x_pos, 25.0, foot_thick / 2.0) * Cylinder(bolt_hole_r, foot_thick + 10.0)

# Two M4 screw holes (4.5 mm dia, parallel to Y, at x = +/-15, z = 35)
screw_hole_r = 4.5 / 2.0
for x_pos in (-15.0, 15.0):
    bracket -= Pos(x_pos, plate_thick / 2.0, 35.0) * Rot(90, 0, 0) * Cylinder(screw_hole_r, plate_thick + 10.0)

# Motor shaft and coupling clearance hole (14.4 mm dia > 14 mm req, at x = 0, z = 35)
shaft_hole_r = 14.4 / 2.0
bracket -= Pos(0.0, plate_thick / 2.0, 35.0) * Rot(90, 0, 0) * Cylinder(shaft_hole_r, plate_thick + 10.0)

result = bracket.clean().solid()
