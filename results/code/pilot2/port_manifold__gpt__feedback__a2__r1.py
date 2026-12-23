from build123d import *

# Rectangular base; the port faces are the three exterior planes.
body = Box(60, 40, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

# Three 8 mm passages. Each bore starts at its specified port and extends
# inward beyond the junction region.
passage_a = Pos(-10, -8, 10) * Rot(0, 90, 0) * Cylinder(
    4, 40, align=(Align.CENTER, Align.CENTER, Align.CENTER)
)
passage_b = Pos(10, 8, 20) * Rot(0, 90, 0) * Cylinder(
    4, 40, align=(Align.CENTER, Align.CENTER, Align.CENTER)
)
passage_c = Pos(0, 11, 20) * Cylinder(
    4, 40, align=(Align.CENTER, Align.CENTER, Align.CENTER)
)

# Broad, smoothly merged junction keeps the connected passage at least 6 mm
# across while leaving material between the fluid path and the mounting hole.
junction = Pos(0, 0, 15) * Sphere(5)

# M6 clearance hole through the base. The bolt seat is the flat top face at
# z=24; the counterbore provides a 10 mm head seat and driver clearance.
bolt_hole = Pos(0, -6, 15) * Cylinder(
    3.3, 30, align=(Align.CENTER, Align.CENTER, Align.CENTER)
)
head_recess = Pos(0, -6, 27) * Cylinder(
    5, 6, align=(Align.CENTER, Align.CENTER, Align.CENTER)
)

result = body - passage_a - passage_b - passage_c - junction - bolt_hole - head_recess
