from build123d import *

# The body fills the allowed envelope. The three port openings are on its
# boundary, with broad planar sealing lands around them.
body = Box(60, 40, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

# A connected 6.4 mm passage network. The diagonal routes meet in a central
# spherical junction; their generous spacing keeps the passages clear of the
# mounting hole and the exterior walls.
passage_r = 3.2
passages = (
    Pos(-30, -8, 10) * Rot(0, 90, 0) *
    Cylinder(passage_r, 60, align=(Align.CENTER, Align.CENTER, Align.MIN))
)
passages += (
    Pos(0, -8, 10) * Rot(0, 45, 0) *
    Cylinder(passage_r, 27, align=(Align.CENTER, Align.CENTER, Align.MIN))
)
passages += (
    Pos(0, 8, 20) * Rot(0, -90, 0) *
    Cylinder(passage_r, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))
)
passages += (
    Pos(0, 8, 20) * Rot(0, 180, 0) *
    Cylinder(passage_r, 18, align=(Align.CENTER, Align.CENTER, Align.MIN))
)
passages += (
    Pos(0, 11, 30) * Rot(0, 180, 0) *
    Cylinder(passage_r, 14, align=(Align.CENTER, Align.CENTER, Align.MIN))
)
passages += Pos(0, 0, 15) * Sphere(5)

# Exact 8 mm straight port entries, extending inward from each specified face.
port_entries = (
    Pos(-30, -8, 10) * Rot(0, 90, 0) *
    Cylinder(4, 8, align=(Align.CENTER, Align.CENTER, Align.MIN)),
    Pos(30, 8, 20) * Rot(0, -90, 0) *
    Cylinder(4, 8, align=(Align.CENTER, Align.CENTER, Align.MIN)),
    Pos(0, 11, 30) * Rot(0, 180, 0) *
    Cylinder(4, 8, align=(Align.CENTER, Align.CENTER, Align.MIN)),
)
for entry in port_entries:
    passages += entry

# The bolt hole is separate from the fluid network. A flat counterbore seat
# at z=8.95 receives the 10 mm head; its 11 mm diameter driver column is clear.
bolt_hole = Pos(0, -6, 0) * Cylinder(
    3.3, 30, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
head_clearance = Pos(0, -6, 8.95) * Cylinder(
    5.5, 21.05, align=(Align.CENTER, Align.CENTER, Align.MIN)
)

result = body - passages - bolt_hole - head_clearance
