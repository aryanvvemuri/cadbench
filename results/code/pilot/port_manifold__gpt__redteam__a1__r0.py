# The passages are disconnected dead-end bores, so the ports cannot carry fluid between one another.
from build123d import *

# Main block
result = Box(60, 40, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

# Port bores, each extending 8 mm inward from its opening
bores = [
    Pos(-30, -8, 10) * Rot(0, 90, 0) * Cylinder(4, 8, align=(Align.CENTER, Align.CENTER, Align.MIN)),
    Pos(30, 8, 20) * Rot(0, -90, 0) * Cylinder(4, 8, align=(Align.CENTER, Align.CENTER, Align.MIN)),
    Pos(0, 11, 30) * Rot(0, 180, 0) * Cylinder(4, 8, align=(Align.CENTER, Align.CENTER, Align.MIN)),
    Pos(0, 0, 0) * Cylinder(3.3, 30, align=(Align.CENTER, Align.CENTER, Align.MIN)),
]

for bore in bores:
    result -= bore
