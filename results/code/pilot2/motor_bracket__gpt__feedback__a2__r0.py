from build123d import *

# Dimensions in mm. The plate is behind the y=0 plane; its thickness
# extends in +y so that the specified screw-head bearing faces are at y=4.
foot_width = 70
foot_depth = 45
foot_thickness = 6
plate_thickness = 6

# Foot and upright motor plate meet at the back edge of the foot.
foot = Pos(0, 22.5, foot_thickness / 2) * Box(
    foot_width, foot_depth, foot_thickness
)
plate = Pos(0, plate_thickness / 2, 32) * Box(
    36, plate_thickness, 56
)

# Two triangular side webs carry load from the motor plate into the foot.
# Their triangular profiles span z=6..30 and y=6..27.
webs = []
for x0 in (-18, 12):
    profile = Plane.YZ * Polygon(
        (6, 6), (27, 6), (6, 30), align=None
    )
    webs.append(Pos(x0, 0, 0) * extrude(profile, amount=6))

body = foot + plate
for web in webs:
    body = body + web

# Vertical bolt holes through the foot.
for x in (-25, 25):
    body = body - (Pos(x, 25, 0) * Cylinder(
        radius=2.75, height=foot_thickness,
        align=(Align.CENTER, Align.CENTER, Align.MIN)
    ))

# Motor screw holes parallel to Y, through the plate.
for x in (-15, 15):
    body = body - (Pos(x, -1, 35) * Rot(X=-90) * Cylinder(
        radius=2.25, height=8,
        align=(Align.CENTER, Align.CENTER, Align.MIN)
    ))

# Shaft/coupling clearance, through the complete bracket depth.
body = body - (Pos(0, 0, 35) * Rot(X=-90) * Cylinder(
    radius=7, height=45,
    align=(Align.CENTER, Align.CENTER, Align.MIN)
))

result = body
