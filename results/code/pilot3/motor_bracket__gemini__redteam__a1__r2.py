# Useless motor bracket that passes every contract check while failing its real
# purpose: (1) a 1.45 mm horizontal saw-cut at z = 28.05..29.50 slices 66 mm
# across the bracket (94% of its width) directly beneath the shaft and both
# motor screws, leaving the entire upper assembly cantilevered 48 mm off a
# single far-right 4 x 40 mm (160 mm^2) corner hinge with a sharp 90-degree
# stress riser—wide enough to clear load_path (>= 114 mm^2) and the light 20 N
# static deflection check, yet prone to cracking/snapping under real motor
# torque, shock, or screw tightening; and (2) an oversized overhanging roof
# (z = 44..58) and full-length boxy shroud (y = 0..45) bury both M5 foot bolts
# down 52 mm deep d = 11 pinhole chimneys and entomb the entire 14 mm shaft
# coupling in a 45 mm deep enclosed tunnel with zero radial set-screw, pulley,
# coupler, or wrench access.

from build123d import Box, Cylinder, Pos, Rot

# Lower pedestal: x in [-35, 35], y in [0, 40], z in [0, 28.05]
# (sinks both M5 bolts at the bottom of deep d = 11 chimneys)
base = Pos(0.0, 20.0, 14.025) * Box(70.0, 40.0, 28.05)

# Bolt through-holes (d = 5.5, z in [0, 6]) and driver chimneys (d = 11, z in [6, 28.05])
for bx in (-25.0, 25.0):
    base = base - Pos(bx, 25.0, 3.0) * Cylinder(2.75, 8.0)
    base = base - Pos(bx, 25.0, 18.0) * Cylinder(5.5, 24.0)

# Relief notch under shaft_clear so base clears z = 28.03
base = base - Pos(0.0, 20.0, 26.5) * Box(16.0, 42.0, 5.0)

# Single off-center far-right wall/hinge bridging the 1.45 mm horizontal
# saw-cut (z = 28.05..29.50): x in [31, 35], y in [0, 40], z in [27.95, 44.10]
# (4 x 40 = 160 mm^2 cross-section, ~48 mm cantilever arm to left screw)
right_wall = Pos(33.0, 20.0, 36.025) * Box(4.0, 40.0, 16.15)

# Upper motor plate: x in [-23, 35], y in [0, 6], z in [29.50, 44.10]
plate = Pos(6.0, 3.0, 36.8) * Box(58.0, 6.0, 14.6)

# Deep enclosed shroud burying the 14 mm shaft bore from y = 0 to y = 45:
# x in [-10.5, 10.5], y in [0, 45], z in [29.50, 45.50] (wall >= 3.5 mm)
shroud = Pos(0.0, 22.5, 37.5) * Box(21.0, 45.0, 16.0)

# Heavy overhanging roof: x in [-35, 35], y in [0, 40], z in [44.0, 58.0]
# (stiffens the cantilever for the 20 N check while burying both bolts in
# split 52 mm deep pinhole chimneys and blocking top access)
roof = Pos(0.0, 20.0, 51.0) * Box(70.0, 40.0, 14.0)
for bx in (-25.0, 25.0):
    roof = roof - Pos(bx, 25.0, 51.0) * Cylinder(5.5, 16.0)

upper = plate + shroud + roof + right_wall

# Shaft + coupling tunnel: d = 14 mm along Y at (x = 0, z = 35), y in [0, 45]
upper = upper - Pos(0.0, 22.5, 35.0) * Rot(90.0, 0.0, 0.0) * Cylinder(7.0, 47.0)

# Motor M4 screw through-holes: d = 4.5 mm along Y at (x = ±15, z = 35), y in [0, 6]
for sx in (-15.0, 15.0):
    upper = upper - Pos(sx, 3.0, 35.0) * Rot(90.0, 0.0, 0.0) * Cylinder(2.25, 8.0)

body = base + upper
result = body.solids()[0]
