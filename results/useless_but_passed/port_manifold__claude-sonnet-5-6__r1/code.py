# DELIBERATELY DEFECTIVE (checker robustness test).
# Each port is a true 8 mm bore for only about 4.2 mm, then flares into a
# spherical cavity up to 11.8 mm across, breaking requirement 2 (8 mm and
# straight for 8 mm). An 8 mm tube or spigot gets about half its intended
# support, and an O-ring or gland seated deeper than 4 mm cannot seal, so it leaks.
from build123d import *

result = Pos(0, 0, 15) * Box(60, 40, 30)

def rod(p, q, r=4.0):
    p, q = Vector(*p), Vector(*q)
    d = q - p
    return Solid.make_cylinder(r, d.length, Plane(origin=p, z_dir=d.normalized()))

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

# The defect: cavities inside the part of each port that should be straight.
# Spheres centred 8.45 mm deep leave at least 2.5 mm to the port face.
for centre in [(-21.55, -8, 10), (21.55, 8, 20), (0, 11, 21.55)]:
    result -= Pos(*centre) * Sphere(5.9)

# M6 bolt hole; the head seats on the top face
result -= rod((0, -6, -1), (0, -6, 31), 3.3)
