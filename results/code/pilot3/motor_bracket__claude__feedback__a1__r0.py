from build123d import *

T_FOOT = 6.0
T_PLATE = 6.0

# Foot: flat base plate on z = 0
foot = Pos(0, 22.5, T_FOOT / 2) * Box(70, 45, T_FOOT)

# Motor plate: back face on y = 0
plate = Pos(0, T_PLATE / 2, 23) * Box(42, T_PLATE, 46)

body = foot + plate

# Two triangular gussets below the screws, clear of the bolt and screw driver columns
for x0 in (-17, 13):
    profile = make_face(
        Polyline(
            (x0, T_PLATE - 0.5, T_FOOT - 0.5),
            (x0, 36, T_FOOT - 0.5),
            (x0, 36, T_FOOT),
            (x0, T_PLATE, 30),
            (x0, T_PLATE - 0.5, 30),
            close=True,
        )
    )
    body += extrude(profile, amount=4, dir=(1, 0, 0))

# M5 bolt holes, vertical
for x in (-25, 25):
    body -= Pos(x, 25, T_FOOT / 2) * Cylinder(2.75, T_FOOT + 4)

# M4 motor screw holes, parallel to Y
for x in (-15, 15):
    body -= Pos(x, T_PLATE / 2, 35) * Rot(90, 0, 0) * Cylinder(2.25, T_PLATE + 4)

# Shaft and coupling clearance
body -= Pos(0, 22.5, 35) * Rot(90, 0, 0) * Cylinder(7.5, 55)

result = body.clean()
