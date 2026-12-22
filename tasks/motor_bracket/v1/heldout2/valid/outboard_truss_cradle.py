"""Valid motor bracket 2: open-top U-saddle with outboard trapezoidal wings.

Circular bolt pads with forward foot arms, an open-top U-saddle motor plate
with circular M4 bosses, and sloped trapezoidal outer gusset wings outside
the M4 screw driver columns and forward of the M5 bolt driver columns.
"""

from build123d import *

# Foot: circular bolt pads (r=9, h=5.5) joined by forward arms and front apron
left_pad = Pos(-25, 25, 0) * Cylinder(
    9.0, 5.5, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
right_pad = Pos(25, 25, 0) * Cylinder(
    9.0, 5.5, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
left_arm = Pos(-25, 12.5, 2.75) * Box(14, 25, 5.5)
right_arm = Pos(25, 12.5, 2.75) * Box(14, 25, 5.5)
front_apron = Pos(0, 9, 2.75) * Box(50, 18, 5.5)

# Motor plate: lower wall + circular bosses centered at (-15, 35) and (15, 35)
plate_wall = Pos(0, 3, 19.5) * Box(50, 6, 31)
left_boss = Plane(origin=(-15, 0, 35), z_dir=(0, 1, 0)) * Cylinder(
    7.5, 6.0, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
right_boss = Plane(origin=(15, 0, 35), z_dir=(0, 1, 0)) * Cylinder(
    7.5, 6.0, align=(Align.CENTER, Align.CENTER, Align.MIN)
)

# Trapezoidal outboard gusset wings at x in [-25, -20] and [20, 25]
wing_profile = Plane.YZ * Polygon((0, 4), (18, 4), (18, 8), (6, 41), (0, 41))
wing_solid = extrude(wing_profile, amount=5.0, dir=(1, 0, 0))
left_wing = Pos(-25, 0, 0) * wing_solid
right_wing = Pos(20, 0, 0) * wing_solid

body = (
    left_pad
    + right_pad
    + left_arm
    + right_arm
    + front_apron
    + plate_wall
    + left_boss
    + right_boss
    + left_wing
    + right_wing
)

# Clear shaft cylinder (r=8.5 > 7) and open top U-slot above z=35
shaft_cut = (
    Plane(origin=(0, -2, 35), z_dir=(0, 1, 0))
    * Cylinder(8.5, 24, align=(Align.CENTER, Align.CENTER, Align.MIN))
    + Pos(0, 3, 40) * Box(17, 12, 10)
)

# M5 foot bolt holes (5.5 mm diameter)
bolt_holes = (
    Pos(-25, 25, 2.75) * Cylinder(2.75, 10)
    + Pos(25, 25, 2.75) * Cylinder(2.75, 10)
)

# M4 motor screw holes (4.5 mm diameter)
screw_holes = (
    Plane(origin=(-15, -2, 35), z_dir=(0, 1, 0))
    * Cylinder(2.25, 12, align=(Align.CENTER, Align.CENTER, Align.MIN))
    + Plane(origin=(15, -2, 35), z_dir=(0, 1, 0))
    * Cylinder(2.25, 12, align=(Align.CENTER, Align.CENTER, Align.MIN))
)

result = body - shaft_cut - bolt_holes - screw_holes
