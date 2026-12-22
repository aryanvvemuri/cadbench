"""Broken motor bracket 3 (deceptive): stepped face across M4 screw landings.

Breaks Requirement 5 (7 mm screw head must land on a flat surface around each M4
hole). The motor plate is 7.5 mm thick for z <= 35 and steps to 4.5 mm thick
for z > 35. Every thickness stays within 4 to 8 mm and the 8 mm driver columns
(y = 8..45) remain clear, but a 3 mm cliff bisects both screw landings at z = 35.
"""

from build123d import *

foot = Pos(0, 17, 3) * Box(68, 34, 6)
lower_plate = Pos(0, 3.75, 20) * Box(46, 7.5, 30)
upper_plate = Pos(0, 2.25, 39) * Box(46, 4.5, 8)
left_gusset = Pos(-21.25, 11, 17) * Box(3.5, 12, 24)
right_gusset = Pos(21.25, 11, 17) * Box(3.5, 12, 24)

body = foot + lower_plate + upper_plate + left_gusset + right_gusset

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
