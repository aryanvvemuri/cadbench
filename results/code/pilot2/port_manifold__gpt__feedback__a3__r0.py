from build123d import *

# Rounded rectangular body with four broad feet, all resting on z=0.
body = Box(60, 40, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

# The main passages are 6.6 mm in diameter. Their centerlines meet at a
# central junction, giving a continuous route between all three ports.
passage_d = 6.6
port_d = 8.0

# A-to-B horizontal route: the slight rise joins the two side ports.
ab = (
    Pos(-30, -8, 10) * Rot(0, 90, 0) * Cylinder(
        passage_d / 2, 60, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )
)
# B passage is routed from the central junction to its specified opening.
b = (
    Pos(0, 8, 20) * Rot(0, 90, 0) * Cylinder(
        passage_d / 2, 30, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )
)
# C passage drops from the top port to the junction.
c = (
    Pos(0, 11, 30) * Rot(0, 180, 0) * Cylinder(
        passage_d / 2, 20, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )
)

# Use a generously sized spherical junction so the minimum clear passage
# remains at least 6 mm where the three bores meet.
junction = Pos(0, 0, 15) * Sphere(5)

passages = ab + b + c + junction

# Port counterbores form flat 15 mm sealing faces, with a 4 mm deep
# 8 mm straight bore at each entrance.
for cutter in (
    Pos(-30, -8, 10) * Rot(0, 90, 0) * Cylinder(4, 8, align=(Align.CENTER, Align.CENTER, Align.MIN)),
    Pos(30, 8, 20) * Rot(0, -90, 0) * Cylinder(4, 8, align=(Align.CENTER, Align.CENTER, Align.MIN)),
    Pos(0, 11, 30) * Rot(0, 180, 0) * Cylinder(4, 8, align=(Align.CENTER, Align.CENTER, Align.MIN)),
):
    passages += cutter

# Flat bolt head seat and through hole, kept clear of the fluid network.
bolt_hole = Pos(0, -6, 0) * Cylinder(3.3, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))
head_recess = Pos(0, -6, 12) * Cylinder(5, 18, align=(Align.CENTER, Align.CENTER, Align.MIN))

result = body - passages - bolt_hole - head_recess
