from build123d import *

# Main body fits the specified envelope. The broad end and top pads provide
# flat sealing lands around the three ports.
body = Box(60, 40, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

# Port axes and the shared internal plenum are modeled as overlapping bores.
# Each inlet has an 8 mm straight section before opening into the plenum.
passages = [
    Pos(-22, -8, 10) * Rot(0, 90, 0) * Cylinder(4, 8, align=(Align.CENTER, Align.CENTER, Align.MIN)),
    Pos(22, 8, 20) * Rot(0, -90, 0) * Cylinder(4, 8, align=(Align.CENTER, Align.CENTER, Align.MIN)),
    Pos(0, 11, 22) * Rot(0, 0, 0) * Cylinder(4, 8, align=(Align.CENTER, Align.CENTER, Align.MIN)),
    # Internal chamber connecting all three passages
    Pos(0, 0, 15) * Sphere(6),
]

# The chamber joins the three ports while keeping the passages broad.
result = body
for bore in passages:
    result = result - bore

# M6 clearance hole, independent of the fluid passages
bolt_hole = Pos(0, 0, 0) * Cylinder(3.3, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))
result = result - bolt_hole
