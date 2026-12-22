"""Broken motor bracket 1 (honest engineering mistake): gussets block bolt driver.

Breaks Requirement 3 (bolt driver column and bolt head landing at (-25, 25) and
(25, 25)). Side stiffening gussets centered at x = +/-25 extend back to
y = 21.5, clearing the 5.5 mm bolt holes (y >= 22.25) while intruding into the
11 mm vertical driver columns (y >= 19.5) and 10 mm bolt head seats (y >= 20).
"""

from build123d import *

foot = Pos(0, 17, 3) * Box(68, 34, 6)
plate = Pos(0, 3, 24) * Box(55, 6, 42)

# Gussets extend to y = 21.5 right in front of the bolt holes at y = 25
left_gusset = Pos(-25, 13.25, 17) * Box(5, 16.5, 24)
right_gusset = Pos(25, 13.25, 17) * Box(5, 16.5, 24)

body = foot + plate + left_gusset + right_gusset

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
