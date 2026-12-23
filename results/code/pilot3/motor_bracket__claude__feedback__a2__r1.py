from build123d import *

# Foot and motor plate (plate top at z=46 leaves 3.5 mm above the shaft hole)
foot = Pos(0, 17.5, 3) * Box(66, 35, 6)
plate = Pos(0, 3, 23) * Box(46, 6, 46)
body = foot + plate

# Two triangular gussets, below the screw columns and inboard of the bolt columns
profile = [(3, 3), (35, 3), (35, 6), (6, 29), (3, 29)]
for x0 in (-18, 14):
    wire = Wire.make_polygon([(x0, y, z) for y, z in profile], close=True)
    body += extrude(Face(wire), amount=4, dir=(1, 0, 0))

# M5 bolt holes, vertical
for x in (-25, 25):
    body -= Pos(x, 25, 3) * Cylinder(radius=2.75, height=20)

# M4 motor screw holes, parallel to Y
for x in (-15, 15):
    body -= Pos(x, 3, 35) * Rot(90, 0, 0) * Cylinder(radius=2.25, height=20)

# Shaft and coupling clearance
body -= Pos(0, 22.5, 35) * Rot(90, 0, 0) * Cylinder(radius=7.5, height=60)

result = body.clean()
