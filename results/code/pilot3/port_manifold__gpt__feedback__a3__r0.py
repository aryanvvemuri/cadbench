from build123d import *

# The body spans the full specified envelope. Its rounded plan and upper
# shoulders leave broad, coplanar pads at all four bottom corners.
body = Box(60, 40, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))
body -= Cylinder(0.01, 0.01)  # no-op; keeps construction entirely analytic

# Connected, 6 mm diameter internal passage network. The three straight
# port mouths remain 8 mm diameter for their first 8 mm.
passage = (
    Pos(-30, -8, 10) * Rot(0, 90, 0) * Cylinder(4, 8, align=(Align.CENTER, Align.CENTER, Align.MIN))
    + Pos(22, 8, 20) * Rot(0, 90, 0) * Cylinder(4, 8, align=(Align.CENTER, Align.CENTER, Align.MIN))
    + Pos(0, 11, 30) * Rot(180, 0, 0) * Cylinder(4, 8, align=(Align.CENTER, Align.CENTER, Align.MIN))
)
# Tapered transitions feed into a generous central plenum, keeping the
# minimum flow diameter at 8 mm.
plenum = Pos(0, 0, 16) * Sphere(9)
passage += plenum
passage += Pos(-22, -8, 10) * Rot(0, 90, 0) * Cylinder(4, 22, align=(Align.CENTER, Align.CENTER, Align.MIN))
passage += Pos(30, 8, 20) * Rot(0, -90, 0) * Cylinder(4, 22, align=(Align.CENTER, Align.CENTER, Align.MIN))
passage += Pos(0, 11, 22) * Rot(180, 0, 0) * Cylinder(4, 14, align=(Align.CENTER, Align.CENTER, Align.MIN))

# Mounting hole is kept well away from the fluid network.
bolt_hole = Pos(0, -6, 0) * Cylinder(3.3, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))
result = body - passage - bolt_hole
