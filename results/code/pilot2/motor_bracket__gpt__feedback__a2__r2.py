from build123d import *

# Foot, 6 mm thick. The bolt seats are at z=6, with unobstructed access above.
result = Pos(0, 22.5, 3) * Box(70, 45, 6)

# Motor plate: its back face is at y=0 and its front face is at y=6.
result += Pos(0, 3, 35) * Box(40, 6, 50)

# Two triangular load paths connect the plate to the foot. Their x positions
# keep them outside the motor screw access columns and the shaft clearance.
for x0 in (-22, 14):
    profile = Plane.YZ * Polygon(
        (6, 6), (42, 6), (6, 30), align=None
    )
    result += Pos(x0, 0, 0) * extrude(profile, amount=8)

# M5 clearance holes through the foot.
for x in (-25, 25):
    result -= Pos(x, 25, 0) * Cylinder(
        2.75, 6, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

# M4 clearance holes through the plate, parallel to Y.
for x in (-15, 15):
    result -= Pos(x, 0, 35) * Rot(X=-90) * Cylinder(
        2.25, 6, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

# Shaft and coupling clearance.
result -= Pos(0, 0, 35) * Rot(X=-90) * Cylinder(
    7, 45, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
