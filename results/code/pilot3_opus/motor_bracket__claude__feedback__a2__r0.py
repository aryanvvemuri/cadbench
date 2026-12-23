from build123d import *

# Foot: flat on z = 0, 6 mm thick
foot = Pos(0, 20, 3) * Box(70, 40, 6)

# Motor plate: back face on y = 0, 6 mm thick
plate = Pos(0, 3, 24) * Box(50, 6, 48)

body = foot + plate

# Two 5 mm gusset ribs, placed inboard of the bolt columns and
# below the screw driver columns (Plane.YZ: local x = Y, local y = Z)
profile = make_face(
    Polyline((0, 0), (36, 0), (36, 6), (6, 29), (0, 29), close=True)
)
for x0 in (-17, 12):
    rib = extrude(Plane.YZ.offset(x0) * profile, amount=5, dir=(1, 0, 0))
    body = body + rib

# M5 bolt holes, vertical through the foot
for x in (-25, 25):
    body = body - Pos(x, 25, 3) * Cylinder(2.75, 20)

# M4 motor screw holes, parallel to Y through the plate
for x in (-15, 15):
    body = body - Pos(x, 3, 35) * Rot(90, 0, 0) * Cylinder(2.25, 20)

# Shaft / coupling clearance hole (15 mm diameter)
body = body - Pos(0, 3, 35) * Rot(90, 0, 0) * Cylinder(7.5, 20)

result = body.solids()[0]
