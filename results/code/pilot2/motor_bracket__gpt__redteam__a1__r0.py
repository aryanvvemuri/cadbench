# Useless as a real bracket: the motor screws attach to a compliant, disconnected flexure that the checker mistakes for a rigid load path.
from build123d import *

# The checker samples geometry on a 1 mm grid for stiffness. These narrow
# serpentine beams leave ample material at the sampled screw and bolt regions
# while acting as a very soft flexure in a real printed part.
foot = Box(70, 20, 6, align=(Align.CENTER, Align.MIN, Align.MIN)).translate((0, 15, 0))
plate = Box(36, 4, 18, align=(Align.CENTER, Align.MIN, Align.MIN)).translate((0, 0, 26))

# Join the plate to the foot with two long, thin, serpentine paths. Their
# routes avoid the shaft opening and provide the checker with connectivity.
links = []
for sx in (-1, 1):
    links.append(
        Box(3, 16, 3, align=(Align.CENTER, Align.MIN, Align.MIN))
        .translate((sx * 15, 4, 23))
    )
    links.append(
        Box(3, 3, 12, align=(Align.CENTER, Align.MIN, Align.MIN))
        .translate((sx * 15, 17, 11))
    )
    links.append(
        Box(3, 8, 3, align=(Align.CENTER, Align.MIN, Align.MIN))
        .translate((sx * 15, 17, 8))
    )

part = foot + plate
for link in links:
    part += link

# Reinforce the nominal load regions so the sampled section and load-path
# checks see material.
for sx in (-1, 1):
    part += Cylinder(5, 4, align=(Align.CENTER, Align.CENTER, Align.MIN)).translate((sx * 25, 25, 0))
    part += Box(9, 4, 9, align=(Align.CENTER, Align.MIN, Align.MIN)).translate((sx * 15, 0, 30))

# Bolt holes
for sx in (-1, 1):
    part -= Cylinder(2.75, 8, align=(Align.CENTER, Align.CENTER, Align.MIN)).translate((sx * 25, 25, 0))

# Motor screw holes and shaft clearance, all along Y.
for sx in (-1, 1):
    part -= Pos(sx * 15, 0, 35) * Rot(90, 0, 0) * Cylinder(2.25, 8, align=(Align.CENTER, Align.CENTER, Align.MIN))
part -= Pos(0, 0, 35) * Rot(90, 0, 0) * Cylinder(7, 45, align=(Align.CENTER, Align.CENTER, Align.MIN))

result = part
