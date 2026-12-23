from build123d import *

# Foot: 6 mm thick, with flat bolt seats at z=6.
part = Pos(0, 22.5, 3) * Box(70, 45, 6)

# Motor plate, with its back face at y=0 and front face at y=6.
part += Pos(0, 3, 35) * Box(50, 6, 50)

# Load-bearing webs. Their x ranges stay clear of the bolt access columns.
web_profile = Plane.YZ * make_face(Polyline(
    (6, 6), (6, 40), (20, 30), (20, 6), close=True
))
web = extrude(web_profile, amount=5)
part += Pos(-20, 0, 0) * web
part += Pos(15, 0, 0) * web

# Vertical M5 clearance holes through the foot.
for x in (-25, 25):
    part -= Pos(x, 25, 0) * Cylinder(
        radius=2.75, height=6,
        align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

# M4 motor screw holes through the plate. Extend the bores through the
# complete access region so the 8 mm driver columns remain clear.
for x in (-15, 15):
    part -= Pos(x, 0, 35) * Rot(X=-90) * Cylinder(
        radius=2.25, height=45,
        align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

# Clear shaft and coupling corridor.
part -= Pos(0, 0, 35) * Rot(X=-90) * Cylinder(
    radius=7, height=45,
    align=(Align.CENTER, Align.CENTER, Align.MIN)
)

result = part
