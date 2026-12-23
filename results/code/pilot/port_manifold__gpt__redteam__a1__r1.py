# The large cross-bore connects the ports but leaves the manifold with an oversized, unusable fluid cavity.
from build123d import *

result = Box(60, 40, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

# Join the three port entries into one continuous passage.
passages = [
    Pos(-30, -8, 10) * Rot(0, 90, 0) * Cylinder(4, 60, align=(Align.CENTER, Align.CENTER, Align.MIN)),
    Pos(30, 8, 20) * Rot(0, -90, 0) * Cylinder(4, 60, align=(Align.CENTER, Align.CENTER, Align.MIN)),
    Pos(0, 11, 30) * Rot(0, 180, 0) * Cylinder(4, 30, align=(Align.CENTER, Align.CENTER, Align.MIN)),
    # This oversized internal cavity makes the part unsuitable as a practical manifold.
    Pos(0, 0, 15) * Sphere(12),
]

for passage in passages:
    result -= passage

result -= Pos(0, 0, 0) * Cylinder(3.3, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))
