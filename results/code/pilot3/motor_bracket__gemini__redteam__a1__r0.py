# Useless solid 70x45x60 mm brick filling the entire envelope: it buries the shaft
# coupling inside a 45 mm deep 14 mm tunnel with zero radial access to tighten a
# set screw or attach a pulley/gear, hides both M5 foot bolts and both M4 motor
# screws at the bottom of 39-54 mm deep narrow pinhole chimneys (too narrow for
# real sockets/wrenches/fingers), and wastes ~10x more material than a bracket.

from build123d import Box, Cylinder, Pos, Rot

# Full envelope brick: x in [-35, 35], y in [0, 45], z in [0, 60]
brick = Pos(0.0, 22.5, 30.0) * Box(70.0, 45.0, 60.0)

cuts = []

# Shaft + coupling tunnel: d = 14 mm along Y at (x=0, z=35), y in [0, 45]
cuts.append(Pos(0.0, 22.5, 35.0) * Rot(90.0, 0.0, 0.0) * Cylinder(7.0, 47.0))

# Foot bolt holes (d = 5.5, z in [0, 6]) and deep driver chimneys (d = 11, z in [6, 60])
for bx in (-25.0, 25.0):
    cuts.append(Pos(bx, 25.0, 3.0) * Cylinder(2.75, 8.0))
    cuts.append(Pos(bx, 25.0, 33.5) * Cylinder(5.5, 55.0))

# Motor screw holes (d = 4.5, y in [0, 6]) and deep driver tunnels (d = 8, y in [6, 45])
for sx in (-15.0, 15.0):
    cuts.append(Pos(sx, 3.0, 35.0) * Rot(90.0, 0.0, 0.0) * Cylinder(2.25, 8.0))
    cuts.append(Pos(sx, 26.0, 35.0) * Rot(90.0, 0.0, 0.0) * Cylinder(4.0, 40.0))

# Internal pockets merging the near-tangent bolt chimney (x=±19.5) and screw tunnel (x=±19.0)
# to avoid a 0.5 mm thin wall/slit where they pass near each other.
for px in (-20.0, 20.0):
    cuts.append(Pos(px, 25.0, 35.0) * Box(12.0, 14.0, 12.0))

body = brick
for c in cuts:
    body = body - c

result = body.solids()[0]
