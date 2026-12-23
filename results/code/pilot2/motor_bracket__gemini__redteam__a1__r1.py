# Useless motor bracket: a floating 70x40.5x52 mm solid monolith hovering 8 mm above
# z = 0 on two narrow 17 mm round pegs (no flat foot plate) and set 4.5 mm behind y = 0
# on two isolated 13.6 mm round nubs (no flat motor plate). It traps the M5 bolts and
# M4 screws inside 52 mm / 37 mm deep narrow blind bores ending in 3.5 mm deep,
# 0.05 mm radial-clearance counterbores (10.1 mm for a 10 mm head, 7.1 mm for a 7 mm
# head) with zero wrench/socket access, and encloses the 14 mm shaft inside a 40.5 mm
# long tunnel with no external access to fit, align, or tighten a coupling/set screw.
# Two internal hidden pockets (y = 15..35, z = 27..43) only clear the 0.5 mm pinch
# between the bolt and screw bores so all walls stay >= 3.25 mm thick.
from build123d import Align, Box, Cylinder, Pos, Rot

# Floating solid block: x in [-35, 35], y in [4.5, 45], z in [8, 60]
part = Pos(0, 4.5, 8) * Box(70, 40.5, 52, align=(Align.CENTER, Align.MIN, Align.MIN))

# Narrow cylindrical legs down to z = 0 at the M5 bolts (overlaps 0.5 mm into block)
for bx in (-25, 25):
    part += Pos(bx, 25, 0) * Cylinder(
        8.5, 8.5, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

# Isolated cylindrical nubs forward to y = 0 at the M4 screws (overlaps 0.5 mm into block)
for sx in (-15, 15):
    part += (
        Pos(sx, 0, 35)
        * Rot(-90, 0, 0)
        * Cylinder(6.8, 5.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    )

# Hidden internal pockets eliminating the 0.5 mm web between bolt (x=+-25, y=25, r=5.5)
# and screw (x=+-15, z=35, r=4.0) bores while keeping all six outer faces closed
for sx in (-1, 1):
    part -= Pos(sx * 20, 15, 27) * Box(
        10, 20, 16, align=(Align.CENTER, Align.MIN, Align.MIN)
    )

# M5 bolt holes (z = 0..4.5, d = 5.5), tight counterbores (z = 4.5..8, d = 10.1),
# and deep blind access bores (z = 8..60, d = 11)
for bx in (-25, 25):
    part -= Pos(bx, 25, -1) * Cylinder(
        2.75, 6.0, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )
    part -= Pos(bx, 25, 4.5) * Cylinder(
        5.05, 4.0, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )
    part -= Pos(bx, 25, 8) * Cylinder(
        5.5, 53, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

# M4 motor screw holes (y = 0..4.5, d = 4.5), tight counterbores (y = 4.5..8, d = 7.1),
# and deep blind access bores (y = 8..45, d = 8)
for sx in (-15, 15):
    part -= (
        Pos(sx, -1, 35)
        * Rot(-90, 0, 0)
        * Cylinder(2.25, 6.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    )
    part -= (
        Pos(sx, 4.5, 35)
        * Rot(-90, 0, 0)
        * Cylinder(3.55, 4.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    )
    part -= (
        Pos(sx, 8, 35)
        * Rot(-90, 0, 0)
        * Cylinder(4.0, 38, align=(Align.CENTER, Align.CENTER, Align.MIN))
    )

# Enclosed motor shaft and coupling tunnel (y = 4.5..45, d = 14)
part -= (
    Pos(0, -1, 35)
    * Rot(-90, 0, 0)
    * Cylinder(7.0, 47, align=(Align.CENTER, Align.CENTER, Align.MIN))
)

result = part
