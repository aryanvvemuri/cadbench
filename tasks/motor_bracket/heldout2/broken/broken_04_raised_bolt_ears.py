"""Broken motor bracket 4 (deceptive): bolt ears hover above z = 0.

Breaks Requirement 2 (the foot must be flat on z = 0 around the M5 bolts).
The central foot sits on z = 0 so the overall bounding box reaches z = 0, and
the bolt ears are 5 mm thick (4..8 mm) with valid holes and driver clearance,
but both ears at (-25, 25) and (25, 25) are raised to z = 2..7, floating 2 mm
above the base plane.
"""

from build123d import *

center_foot = Pos(0, 16, 3) * Box(34, 32, 6)
left_ear = Pos(-25, 25, 4.5) * Box(18, 18, 5)
right_ear = Pos(25, 25, 4.5) * Box(18, 18, 5)

plate = Pos(0, 3, 24) * Box(46, 6, 42)
left_gusset = Pos(-21.25, 10.5, 17) * Box(3.5, 11, 24)
right_gusset = Pos(21.25, 10.5, 17) * Box(3.5, 11, 24)

body = center_foot + left_ear + right_ear + plate + left_gusset + right_gusset

shaft_cut = Plane(origin=(0, -2, 35), z_dir=(0, 1, 0)) * Cylinder(
    8.5, 12, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
bolt_holes = (
    Pos(-25, 25, 4.5) * Cylinder(2.75, 10)
    + Pos(25, 25, 4.5) * Cylinder(2.75, 10)
)
screw_holes = (
    Plane(origin=(-15, -2, 35), z_dir=(0, 1, 0))
    * Cylinder(2.25, 12, align=(Align.CENTER, Align.CENTER, Align.MIN))
    + Plane(origin=(15, -2, 35), z_dir=(0, 1, 0))
    * Cylinder(2.25, 12, align=(Align.CENTER, Align.CENTER, Align.MIN))
)

result = body - shaft_cut - bolt_holes - screw_holes
