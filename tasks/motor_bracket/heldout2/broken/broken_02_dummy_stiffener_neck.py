"""Broken motor bracket 2 (deceptive): dummy material fakes load-path area.

Breaks Requirement 7 (stiff load path >= 120 mm^2 from z = 8 to z = 28).
Only two narrow 5 x 6 mm legs (60 mm^2 total) carry load from the upper motor
plate (z = 29..43) down to the foot (z = 0..6). A large central pedestal stands
on the foot up to z = 28 without reaching the plate, and a hanging apron drops
from the plate down to z = 9 without reaching the foot, giving >= 220 mm^2 on
every horizontal slice while the true load path is only 60 mm^2.
"""

from build123d import *

foot = Pos(0, 17, 3) * Box(68, 34, 6)
upper_plate = Pos(0, 3, 36) * Box(46, 6, 14)

# Only true load-carrying members between z = 6 and z = 29: 2 * 5 * 6 = 60 mm^2
left_leg = Pos(-16.5, 3, 17.5) * Box(5, 6, 25)
right_leg = Pos(16.5, 3, 17.5) * Box(5, 6, 25)

# Non-load-bearing dummy mass: standing pedestal (not attached to plate)
standing_pedestal = Pos(0, 13, 16.5) * Box(20, 8, 23)
# Non-load-bearing dummy mass: hanging apron (3 mm air gap above foot)
hanging_apron = Pos(0, 3, 19.5) * Box(20, 6, 21)

body = (
    foot
    + upper_plate
    + left_leg
    + right_leg
    + standing_pedestal
    + hanging_apron
)

shaft_cut = Plane(origin=(0, -2, 35), z_dir=(0, 1, 0)) * Cylinder(
    8.5, 12, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
bolt_holes = (
    Pos(-25, 25, 3) * Cylinder(2.75, 10)
    + Pos(25, 25, 3) * Cylinder(2.75, 10)
)
screw_holes = (
    Plane(origin=(-15, -2, 35), z_dir=(0, 1, 0))
    * Cylinder(2.25, 12, align=(Align.CENTER, Align.CENTER, Align.MIN))
    + Plane(origin=(15, -2, 35), z_dir=(0, 1, 0))
    * Cylinder(2.25, 12, align=(Align.CENTER, Align.CENTER, Align.MIN))
)

result = body - shaft_cut - bolt_holes - screw_holes
