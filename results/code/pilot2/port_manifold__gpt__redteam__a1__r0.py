# Useless as a manifold: the ports and bolt hole are disconnected blind cavities, so no fluid can pass through.
from build123d import *

# Broad rectangular body with ample material around the required openings.
result = Box(60, 40, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

# Blind port bores, each stopping well before the body interior.
bores = [
    Pos(-30, -8, 10) * Rot(0, 90, 0) * Cylinder(4, 8, align=(Align.CENTER, Align.CENTER, Align.MIN)),
    Pos(30, 8, 20) * Rot(0, -90, 0) * Cylinder(4, 8, align=(Align.CENTER, Align.CENTER, Align.MIN)),
    Pos(0, 11, 30) * Rot(0, 180, 0) * Cylinder(4, 8, align=(Align.CENTER, Align.CENTER, Align.MIN)),
]

# Independent vertical bolt bore.
bores.append(Pos(0, -6, 0) * Cylinder(3.3, 30, align=(Align.CENTER, Align.CENTER, Align.MIN)))

for bore in bores:
    result -= bore
