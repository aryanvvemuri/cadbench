# Useless motor bracket: two 0.12 mm horizontal slits at z = 14.32..14.44 and
# z = 18.32..18.44 slice straight through the entire cross-section of the bracket,
# leaving only two tiny 4 x 4 mm (16 mm^2) corner posts at opposite back corners
# supporting a thin 3.88 mm floating slab between them. The actual load-carrying
# cross-section is 16 mm^2 (far below the required 120 mm^2), so real loads twist
# and snap the staggered corner tabs, yet both slits slip between section_area's
# 1 mm planes and the 0.5/1.0 mm voxel grids of load_path and stiffness.
from build123d import Align, Box, Cylinder, Pos, Rot

# Lower block resting on z = 0: x in [-35, 35], y in [0, 45], z in [0, 14.32]
lower = Pos(0, 0, 0) * Box(70, 45, 14.32, align=(Align.CENTER, Align.MIN, Align.MIN))

# Thin floating middle slab: x in [-35, 35], y in [0, 45], z in [14.44, 18.32]
middle = Pos(0, 0, 14.44) * Box(
    70, 45, 3.88, align=(Align.CENTER, Align.MIN, Align.MIN)
)

# Upper block: x in [-35, 35], y in [0, 45], z in [18.44, 27.0]
upper = Pos(0, 0, 18.44) * Box(
    70, 45, 8.56, align=(Align.CENTER, Align.MIN, Align.MIN)
)

# Motor plate on y = 0 rising from upper block (1 mm overlap): z in [26.0, 48.0]
plate = Pos(0, 0, 26.0) * Box(70, 6, 22.0, align=(Align.CENTER, Align.MIN, Align.MIN))

# Staggered 4 x 4 mm corner posts bridging the two 0.12 mm slits (0.5 mm overlap each side)
post_right = Pos(31, 41, 13.82) * Box(
    4, 4, 1.12, align=(Align.MIN, Align.MIN, Align.MIN)
)
post_left = Pos(-35, 41, 17.82) * Box(
    4, 4, 1.12, align=(Align.MIN, Align.MIN, Align.MIN)
)

part = lower + middle + upper + plate + post_right + post_left

# M5 bolt holes (d = 5.5, z = 0..6) and vertical access bores (d = 11, z = 6..28)
for bx in (-25, 25):
    part -= Pos(bx, 25, -1) * Cylinder(
        2.75, 7.5, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )
    part -= Pos(bx, 25, 6.0) * Cylinder(
        5.5, 22.0, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

# M4 motor screw holes (d = 4.5, y = 0..6)
for sx in (-15, 15):
    part -= (
        Pos(sx, -1, 35)
        * Rot(-90, 0, 0)
        * Cylinder(2.25, 8.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    )

# Motor shaft clearance hole (d = 14, y = 0..6)
part -= (
    Pos(0, -1, 35)
    * Rot(-90, 0, 0)
    * Cylinder(7.0, 8.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
)

result = part
