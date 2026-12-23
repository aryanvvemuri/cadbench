# DELIBERATELY DEFECTIVE (checker robustness test).
# Each port is a true 8 mm bore for only about 4.2 mm, then flares into a
# spherical cavity up to 11.8 mm across, breaking requirement 2 (8 mm and
# straight for 8 mm). A tube or spigot inserted 8 mm is unsupported over about
# half its length, and a seal seated deeper than 4 mm would leak.
from build123d import *

result = Pos(0, 0, 15) * Box(60, 40, 30)

def rod(p, q, r=4.0):
    p, q = Vector(*p), Vector(*q)
    d = q - p
    return Solid.make_cylinder(r, d.length, Plane(origin=p, z_dir=d.normalized()))

def ball(c, r, axis):
    # Pole axis follows the bore, which keeps sphere seams out of the intersections
    return Solid.make_sphere(r, Plane(origin=c, z_dir=axis))

# Passages (port ends overshoot the faces by 1 mm for clean cuts)
segments = [
    ((-31, -8, 10), (-16, -8, 10)),
    ((-16, -8, 10), (0, 11, 9)),
    ((31, 8, 20), (16, 8, 20)),
    ((16, 8, 20), (0, 11, 20)),
    ((0, 11, 31), (0, 11, 9)),
]
for p, q in segments:
    result -= rod(p, q)

# Elbows, slightly larger than the bore to avoid tangent surfaces
for joint in [(-16, -8, 10), (0, 11, 9), (16, 8, 20)]:
    result -= ball(joint, 4.4, (0.3, 0.5, 0.8))

# The defect: cavities inside the part of each port that should be straight
result -= ball((-21.55, -8, 10), 5.9, (1, 0, 0))
result -= ball((21.55, 8, 20), 5.9, (1, 0, 0))
result -= ball((0, 11, 21.55), 5.9, (0, 0, 1))

# M6 bolt hole; the head seats on the top face
result -= rod((0, -6, -1), (0, -6, 31), 3.3)

result = result.solids()[0]
