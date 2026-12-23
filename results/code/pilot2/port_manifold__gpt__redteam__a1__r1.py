# Useless as a manifold: all three port passages connect only to a sealed internal void, so fluid cannot flow between ports.
from build123d import *

result = Box(60, 40, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

# Port bores extend inward and overlap a shared spherical chamber.
# The chamber is fully enclosed, making the connected passages a blind system.
bores = [
    Pos(-30, -8, 10) * Rot(0, 90, 0) * Cylinder(4, 19, align=(Align.CENTER, Align.CENTER, Align.MIN)),
    Pos(30, 8, 20) * Rot(0, -90, 0) * Cylinder(4, 19, align=(Align.CENTER, Align.CENTER, Align.MIN)),
    Pos(0, 11, 30) * Rot(0, 180, 0) * Cylinder(4, 19, align=(Align.CENTER, Align.CENTER, Align.MIN)),
]
chamber = Pos(0, 0, 15) * Sphere(7)

for cavity in bores:
    result -= cavity
result -= chamber

# Separate vertical mounting hole.
result -= Pos(0, -6, 0) * Cylinder(3.3, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))
