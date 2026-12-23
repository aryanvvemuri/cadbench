# Useless motor bracket exploiting the z = 28 ceiling on section_area/load_path
# and the lack of stress/torque/ergonomic checks: a 1.25 mm horizontal saw-cut
# at z = 28.05..29.30 slices almost completely through the bracket so the entire
# motor plate hangs cantilevered off a single off-center 9x5 mm (45 mm^2) plastic
# tab under the right corner, far below the 120 mm^2 load-path requirement and
# prone to snapping immediately under motor torque, vibration, or screw tightening,
# while burying the shaft coupling inside a 45 mm deep rectangular tunnel with no
# radial set-screw access and sinking both bolts into 22 mm deep pinhole chimneys.

from build123d import Box, Cylinder, Pos, Rot

# Lower pedestal: x in [-35, 35], y in [0, 35], z in [0, 28.05]
# (sinks both M5 foot bolts at the bottom of 22 mm deep d=11 chimneys)
base = Pos(0.0, 17.5, 14.025) * Box(70.0, 35.0, 28.05)

# Bolt through-holes (d=5.5, z in [0, 6]) and deep driver chimneys (d=11, z in [6, 28.05])
for bx in (-25.0, 25.0):
    base = base - Pos(bx, 25.0, 3.0) * Cylinder(2.75, 8.0)
    base = base - Pos(bx, 25.0, 18.0) * Cylinder(5.5, 24.0)

# Square relief notch under the shaft zone so shaft_clear does not graze z = 28.05
base = base - Pos(0.0, 17.5, 26.5) * Box(15.0, 37.0, 5.0)

# Single fragile off-center neck bridging the 1.25 mm horizontal gap (z = 28.05..29.30):
# x in [10, 19], y in [0, 5], z in [27.95, 29.40] (45 mm^2 cross-section, ~29.5 mm arm to left screw)
tab = Pos(14.5, 2.5, 28.675) * Box(9.0, 5.0, 1.45)

# Upper motor plate: x in [-22, 22], y in [0, 6], z in [29.30, 50.0]
plate = Pos(0.0, 3.0, 39.65) * Box(44.0, 6.0, 20.7)

# Deep boxy shroud burying the 14 mm shaft bore all the way from y = 0 to y = 45
# (x in [-10.3, 10.3], y in [0, 45], z in [29.30, 45.5], wall >= 3.3 mm)
shroud = Pos(0.0, 22.5, 37.4) * Box(20.6, 45.0, 16.2)

upper = plate + shroud

# Shaft + coupling tunnel: d = 14 mm along Y at (x=0, z=35), y in [0, 45]
upper = upper - Pos(0.0, 22.5, 35.0) * Rot(90.0, 0.0, 0.0) * Cylinder(7.0, 47.0)

# Motor M4 screw through-holes: d = 4.5 mm along Y at (x=±15, z=35), y in [0, 6]
for sx in (-15.0, 15.0):
    upper = upper - Pos(sx, 3.0, 35.0) * Rot(90.0, 0.0, 0.0) * Cylinder(2.25, 8.0)

body = base + tab + upper
result = body.solids()[0]
