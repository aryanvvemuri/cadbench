from build123d import *

def box(x0, x1, y0, y1, z0, z1):
    return Pos(x0, y0, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=(Align.MIN, Align.MIN, Align.MIN))

# Foot (6 mm thick) and motor plate (6 mm thick)
foot = box(-35, 35, 0, 45, 0, 6)
plate = box(-22, 22, 0, 6, 0, 46)
body = foot + plate

# Triangular gussets, clear of the bolt and screw access columns
for x0 in (-19.5, 15.0):
    pts = [(x0, 5, 5), (x0, 40, 5), (x0, 40, 6), (x0, 6, 30), (x0, 5, 30)]
    face = make_face(Polyline(*pts, close=True))
    body += extrude(face, amount=4.5, dir=(1, 0, 0))

# Vertical M5 bolt holes
for x in (-25, 25):
    body -= Pos(x, 25, 3) * Cylinder(5.5 / 2, 20)

# Motor screw holes along Y
for x in (-15, 15):
    body -= Pos(x, 3, 35) * Rot(90, 0, 0) * Cylinder(4.5 / 2, 20)
    # keep the screw head seat and driver path clear in front of the plate
    body -= Pos(x, 26, 35) * Rot(90, 0, 0) * Cylinder(4.1, 40)

# Shaft and coupling clearance
body -= Pos(0, 22.5, 35) * Rot(90, 0, 0) * Cylinder(7.1, 55)

result = body.solids()[0]
