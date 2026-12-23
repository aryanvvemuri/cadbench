# DELIBERATELY DEFECTIVE (checker robustness test).
# Each port is a true 8 mm bore for only about 4 mm, then balloons to 12 mm
# from 4.05 to 8 mm depth, breaking requirement 2 (8 mm straight for 8 mm).
# An 8 mm tube or spigot fitting gets half the intended support, and a radial
# O-ring seated deeper than 4 mm seals against nothing and leaks.
# The checks only limit the maximum bore over the first 4 mm (the seal-face tubes).
from build123d import *

result = Pos(0, 0, 15) * Box(60, 40, 30)

def rod(p, q, r=4.0):
    p, q = Vector(*p), Vector(*q)
    d = q - p
    return Solid.make_cylinder(r, d.length, Plane(origin=p, z_dir=d.normalized()))

# passages
paths = [
    [(-30, -8, 10), (-16, -8, 10), (0, 11, 10), (0, 11, 20)],
    [(30, 8, 20), (16, 8, 20), (0, 11, 20)],
    [(0, 11, 30), (0, 11, 20)],
]
for path in paths:
    for p, q in zip(path, path[1:]):
        result -= rod(p, q)

for joint in [(-16, -8, 10), (0, 11, 10), (16, 8, 20), (0, 11, 20)]:
    result -= Pos(*joint) * Sphere(4)

# the defect: oversized chambers inside the "straight" part of each port
result -= rod((-25.95, -8, 10), (-22, -8, 10), 6)
result -= rod((25.95, 8, 20), (22, 8, 20), 6)
result -= rod((0, 11, 25.95), (0, 11, 22), 6)

# M6 bolt hole, head seats on the top face
result -= rod((0, -6, -1), (0, -6, 31), 3.3)
