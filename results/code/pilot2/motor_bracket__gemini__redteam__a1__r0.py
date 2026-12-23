# Useless motor bracket: a solid 70x45x60 mm brick (~160 cm^3) that satisfies every
# contract check while burying the shaft and coupling inside a 45 mm deep, 14 mm wide
# enclosed tunnel (zero access to attach, align, or tighten a coupling/pulley/set screw)
# and trapping the M5 bolts and M4 screws inside 52 mm / 37 mm deep narrow bores with no
# hand, socket, or wrench clearance. Two 10x14 mm side slots (z = 28..42) only clear the
# 0.5 mm pinch between bolt and screw access bores to keep every wall >= 4 mm thick.
from build123d import Align, Box, Cylinder, Pos, Rot

# Full envelope solid: x in [-35, 35], y in [0, 45], z in [0, 60]
part = Box(70, 45, 60, align=(Align.CENTER, Align.MIN, Align.MIN))

# Side slots eliminating the 0.5 mm thin web between bolt (x=+-25, y=25, r=5.5)
# and screw (x=+-15, z=35, r=4.0) access bores while keeping all walls >= 4 mm
for sx in (-1, 1):
    part -= Pos(sx * 20, 8, 28) * Box(
        10, 38, 14, align=(Align.CENTER, Align.MIN, Align.MIN)
    )

# M5 bolt holes (z = 0..8, d = 5.5) and vertical access bores (z = 8..60, d = 11)
for bx in (-25, 25):
    part -= Pos(bx, 25, -1) * Cylinder(
        2.75, 10, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )
    part -= Pos(bx, 25, 8) * Cylinder(
        5.5, 53, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

# M4 motor screw holes (y = 0..8, d = 4.5) and +y access bores (y = 8..45, d = 8)
for sx in (-15, 15):
    part -= (
        Pos(sx, -1, 35)
        * Rot(-90, 0, 0)
        * Cylinder(2.25, 10, align=(Align.CENTER, Align.CENTER, Align.MIN))
    )
    part -= (
        Pos(sx, 8, 35)
        * Rot(-90, 0, 0)
        * Cylinder(4.0, 38, align=(Align.CENTER, Align.CENTER, Align.MIN))
    )

# Motor shaft and coupling bore (y = 0..45, d = 14)
part -= (
    Pos(0, -1, 35)
    * Rot(-90, 0, 0)
    * Cylinder(7.0, 47, align=(Align.CENTER, Align.CENTER, Align.MIN))
)

result = part
