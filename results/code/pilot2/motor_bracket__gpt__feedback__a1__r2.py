from build123d import *

# The foot spans the full allowed width and provides 6 mm of material
# around the vertical bolt holes.
result = Box(70, 45, 6, align=(Align.CENTER, Align.MIN, Align.MIN))

# Two substantial triangular webs carry load from the motor plate into the
# foot. Their x positions leave the bolt access columns clear.
for x_start in (-21, 15):
    web_profile = Plane.YZ * Polygon(
        (0, 6), (0, 35), (31, 6), align=None
    )
    result += Pos(x_start, 0, 0) * extrude(web_profile, amount=6)

# Motor plate with broad, flat screw-head seating faces.
result += Pos(0, 0, 6) * Box(
    40, 6, 45, align=(Align.CENTER, Align.MIN, Align.MIN)
)

# Vertical M5 clearance holes through the foot.
for x in (-25, 25):
    result -= Pos(x, 25, 0) * Cylinder(
        2.75, 6, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

# Parallel-to-Y M4 clearance holes through the motor plate.
for x in (-15, 15):
    result -= Pos(x, 0, 35) * Rot(X=-90) * Cylinder(
        2.25, 6, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

# Shaft and coupling clearance, continuing through the entire bracket depth.
result -= Pos(0, 0, 35) * Rot(X=-90) * Cylinder(
    7, 45, align=(Align.CENTER, Align.CENTER, Align.MIN)
)

# Preserve the full vertical bolt and driver access volumes above the foot.
for x in (-25, 25):
    result -= Pos(x, 25, 8) * Cylinder(
        5.5, 52, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

# Preserve the screw and driver approach volumes from y=8 to the rear limit.
for x in (-15, 15):
    result -= Pos(x, 8, 35) * Rot(X=-90) * Cylinder(
        4, 37, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )
