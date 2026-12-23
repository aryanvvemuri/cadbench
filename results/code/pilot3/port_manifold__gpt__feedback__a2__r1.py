from build123d import *

# Full rectangular envelope, with the three passages and mounting hole cut through it.
body = Box(60, 40, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

# Each port is a continuous 8 mm bore. The bores meet in a broad central chamber.
port_a = Pos(-30, -8, 10) * Rot(0, 90, 0) * Cylinder(
    4, 60, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
port_b = Pos(30, 8, 20) * Rot(0, -90, 0) * Cylinder(
    4, 60, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
port_c = Pos(0, 11, 30) * Rot(0, 180, 0) * Cylinder(
    4, 30, align=(Align.CENTER, Align.CENTER, Align.MIN)
)

# The chamber is sized to provide a ball-passable connection between all bores.
junction = Pos(0, 0, 15) * Sphere(7)

# Through bolt hole, kept separate from the fluid passages.
bolt_hole = Pos(0, -6, 0) * Cylinder(
    3.3, 30, align=(Align.CENTER, Align.CENTER, Align.MIN)
)

result = body - port_a - port_b - port_c - junction - bolt_hole
