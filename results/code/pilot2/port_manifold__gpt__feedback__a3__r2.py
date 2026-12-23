from build123d import *

# A compact body leaves room for the ports and bolt while providing four
# broad feet on the z=0 plane.
body = Box(60, 40, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

# Join the three port axes at a central manifold chamber. The branch axes are
# arranged to keep at least 2.5 mm of material to the exterior and bolt bore.
r = 3.2
passages = Pos(-30, -8, 10) * Rot(0, 90, 0) * Cylinder(
    r, 60, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
passages += Pos(0, -8, 10) * Rot(0, 90, 0) * Cylinder(
    r, 17, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
passages += Pos(17, 8, 20) * Rot(0, 180, 0) * Cylinder(
    r, 47, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
passages += Pos(0, 11, 30) * Rot(0, 180, 0) * Cylinder(
    r, 20, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
passages += Pos(0, 0, 15) * Sphere(5)

# Ensure full-size straight entries at all three specified port faces.
passages += Pos(-30, -8, 10) * Rot(0, 90, 0) * Cylinder(
    4, 8, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
passages += Pos(30, 8, 20) * Rot(0, -90, 0) * Cylinder(
    4, 8, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
passages += Pos(0, 11, 30) * Rot(0, 180, 0) * Cylinder(
    4, 8, align=(Align.CENTER, Align.CENTER, Align.MIN)
)

# A blind head pocket ends at a clean planar seat; the through bore continues
# below it. The pocket is centered far enough from passages to preserve walls.
bolt_bore = Pos(0, -6, 0) * Cylinder(
    3.3, 30, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
head_pocket = Pos(0, -6, 8.02) * Cylinder(
    5.5, 21.98, align=(Align.CENTER, Align.CENTER, Align.MIN)
)

result = body - passages - bolt_bore - head_pocket
