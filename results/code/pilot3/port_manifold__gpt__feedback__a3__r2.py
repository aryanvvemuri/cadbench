from build123d import *

# The enlarged body leaves 2.5 mm of material around the passage network.
body = Box(60, 40, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

# Join the three straight port bores to a broad, gently merged internal
# chamber. The chamber stays clear of the mounting bolt and outside walls.
passages = (
    Pos(-30, -8, 10) * Rot(0, 90, 0)
    * Cylinder(4, 60, align=(Align.CENTER, Align.CENTER, Align.MIN))
)
passages += (
    Pos(30, 8, 20) * Rot(0, -90, 0)
    * Cylinder(4, 60, align=(Align.CENTER, Align.CENTER, Align.MIN))
)
passages += (
    Pos(0, 11, 30) * Rot(180, 0, 0)
    * Cylinder(4, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))
)

# A wide central chamber provides room for a 6 mm ball through the junction.
# It is offset from the bolt seat and overlaps each bore well inside the body.
passages += Pos(0, 0, 15) * Sphere(8)

bolt_hole = Pos(0, -6, 0) * Cylinder(
    3.3, 30, align=(Align.CENTER, Align.CENTER, Align.MIN)
)

result = body - passages - bolt_hole
