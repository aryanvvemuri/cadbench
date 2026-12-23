from build123d import *

# Foot: 6 mm thick, with broad flat seating pads around both bolt holes.
foot = Pos(0, 22.5, 3) * Box(70, 45, 6)

# Motor plate, from y=0 to y=6. Its screw holes are centered at z=35.
plate = Pos(0, 3, 35) * Box(50, 6, 50)

# Two triangular side webs carry the motor-plate load down to the foot.
# Their sloped edges connect the screw region to the bolt-pad region.
web_profile = Plane.YZ * make_face(Polyline(
    (6, 6), (6, 40), (25, 30), (25, 6), close=True
))
web = extrude(web_profile, amount=3)
left_web = Pos(-22, 0, 0) * web
right_web = Pos(19, 0, 0) * web

part = foot + plate + left_web + right_web

# Vertical M5 clearance holes through the foot.
for x in (-25, 25):
    part -= Pos(x, 25, 0) * Cylinder(
        radius=2.75, height=6, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

# Motor screw holes through the plate, parallel to Y.
for x in (-15, 15):
    part -= Pos(x, 0, 35) * Rot(X=-90) * Cylinder(
        radius=2.25, height=6, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

# Keep the shaft and coupling corridor clear through the full specified range.
part -= Pos(0, 0, 35) * Rot(X=-90) * Cylinder(
    radius=7, height=45, align=(Align.CENTER, Align.CENTER, Align.MIN)
)

result = part
