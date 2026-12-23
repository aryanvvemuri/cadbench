# This manifold is useless because its passages are sealed off from the three exterior ports.
from build123d import *

result = Box(60, 40, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

# Hidden internal cavity, isolated from the exterior and mounting hole.
result -= Pos(0, 0, 15) * Sphere(6)

# Through mounting hole.
result -= Cylinder(3.3, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))
