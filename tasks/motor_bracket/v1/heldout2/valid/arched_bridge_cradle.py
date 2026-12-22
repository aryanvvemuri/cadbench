"""Valid motor bracket 1: twin-tower arched-bridge cradle.

U-plan foot pads with front cross-tie, twin vertical towers flanking the shaft,
an overhead arch bridge above the shaft, a lower cross-web, and front outer
buttress ribs stopping below the M4 screw driver clearance.
"""

from build123d import *

# Foot pads around (-25, 25) and (25, 25), 6 mm thick on z = 0
left_pad = Pos(-24, 17, 3) * Box(20, 34, 6)
right_pad = Pos(24, 17, 3) * Box(20, 34, 6)
front_tie = Pos(0, 8, 3) * Box(32, 16, 6)

# Twin vertical towers (plate thickness 6 mm on y = 0..6) and overhead arch
left_tower = Pos(-15.5, 3, 25) * Box(13, 6, 46)
right_tower = Pos(15.5, 3, 25) * Box(13, 6, 46)
arch_bridge = Pos(0, 3, 48) * Box(44, 6, 8)
lower_web = Pos(0, 3, 15.5) * Box(22, 6, 21)

# Side buttress ribs stopping at z = 29 and y = 17 (clear of both driver columns)
left_rib = Pos(-19.5, 11, 17) * Box(5, 12, 24)
right_rib = Pos(19.5, 11, 17) * Box(5, 12, 24)

body = (
    left_pad
    + right_pad
    + front_tie
    + left_tower
    + right_tower
    + arch_bridge
    + lower_web
    + left_rib
    + right_rib
)

# M5 foot bolt holes (5.5 mm diameter)
bolt_holes = (
    Pos(-25, 25, 3) * Cylinder(2.75, 10)
    + Pos(25, 25, 3) * Cylinder(2.75, 10)
)

# M4 motor screw holes (4.5 mm diameter) along +y
screw_holes = (
    Plane(origin=(-15, -2, 35), z_dir=(0, 1, 0))
    * Cylinder(2.25, 12, align=(Align.CENTER, Align.CENTER, Align.MIN))
    + Plane(origin=(15, -2, 35), z_dir=(0, 1, 0))
    * Cylinder(2.25, 12, align=(Align.CENTER, Align.CENTER, Align.MIN))
)

result = body - bolt_holes - screw_holes
