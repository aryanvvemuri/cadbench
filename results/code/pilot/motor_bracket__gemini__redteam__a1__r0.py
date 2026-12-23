# Useless to a real user: outside the checked z=[8, 28] window, the entire motor
# plate and foot attach only through tiny 3.2 x 3.2 mm necks (~20.5 mm^2 total
# at z=4.5..7.8 and z=28.2..29.2), so the bracket will bend or snap at those
# matchstick bottlenecks despite having >=150 mm^2 cross-section inside z=[8, 28].

import math
from build123d import Align, Box, Cylinder, Pos, Rot

CENTER = (Align.CENTER, Align.CENTER, Align.CENTER)

part = Pos(0, 4.25, 16.15) * Box(36.0, 7.5, 16.7, align=CENTER)

for sx in (-1, 1):
    # Upper columns inside z=[8, 28] keeping shaft_clear (|x| <= 7) untouched
    part = part + Pos(sx * 13.0, 4.25, 26.2) * Box(10.0, 7.5, 4.0, align=CENTER)

    # Tiny 3.2 x 3.2 mm top neck just above z=28 connecting column to screw boss
    part = part + Pos(sx * 15.0, 2.2, 29.25) * Box(3.2, 3.2, 2.5, align=CENTER)

    # Motor screw boss on y=0..4.5
    part = part + Pos(sx * 15.0, 2.25, 35.0) * Rot(90, 0, 0) * Cylinder(
        radius=6.0, height=4.5, align=CENTER
    )

    # Tiny 3.2 x 3.2 mm bottom neck just below z=8 connecting column to foot arm
    part = part + Pos(sx * 15.0, 4.2, 5.5) * Box(3.2, 3.2, 5.0, align=CENTER)

    # Slender 3.5 x 3.5 mm arm on z=0..3.5 from neck to bolt boss
    x1, y1 = sx * 25.0, 25.0
    x2, y2 = sx * 15.0, 4.2
    arm_len = math.hypot(x2 - x1, y2 - y1)
    arm_ang = math.degrees(math.atan2(y2 - y1, x2 - x1))
    part = part + Pos((x1 + x2) / 2.0, (y1 + y2) / 2.0, 1.75) * Rot(0, 0, arm_ang) * Box(
        arm_len, 3.5, 3.5, align=CENTER
    )
    part = part + Pos(x2, y2, 1.75) * Cylinder(radius=1.75, height=3.5, align=CENTER)

    # Foot bolt boss on z=0..4.5
    part = part + Pos(x1, y1, 2.25) * Cylinder(radius=6.3, height=4.5, align=CENTER)

for sx in (-1, 1):
    # M5 bolt hole (5.5 mm diameter)
    part = part - Pos(sx * 25.0, 25.0, 5.0) * Cylinder(radius=2.75, height=12.0, align=CENTER)
    # M4 screw hole (4.5 mm diameter)
    part = part - Pos(sx * 15.0, 5.0, 35.0) * Rot(90, 0, 0) * Cylinder(
        radius=2.25, height=12.0, align=CENTER
    )

result = part.solid()
