from build123d import *

# Foot, with full thickness at both bolt locations.
body = Pos(0, 25, 0) * Box(
    60, 14, 6, align=(Align.CENTER, Align.CENTER, Align.MIN)
)

# Motor plate at y=0. It extends upward from the foot.
body += Pos(0, 0, 6) * Box(
    46, 6, 50, align=(Align.CENTER, Align.MIN, Align.MIN)
)

# Two wide, connected gussets form continuous load paths from the plate
# to the foot while staying clear of the shaft and bolt access columns.
for x in (-20, 15):
    gusset = Plane.YZ * make_face(
        Polygon((6, 6), (20, 6), (6, 30), align=None)
    )
    body += Pos(x, 0, 0) * extrude(gusset, amount=5)

# Low webs tie the gussets into the foot and plate.
for x in (-17.5, 17.5):
    body += Pos(x, 10, 6) * Box(
        5, 8, 4, align=(Align.CENTER, Align.MIN, Align.MIN)
    )

# M5 vertical through holes.
for x in (-25, 25):
    body -= Pos(x, 25, 0) * Cylinder(
        2.75, 6, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

# M4 motor screw through holes, parallel to Y.
for x in (-15, 15):
    body -= Pos(x, 0, 35) * Rot(X=-90) * Cylinder(
        2.25, 6, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

# Shaft and coupling clearance.
body -= Pos(0, 0, 35) * Rot(X=-90) * Cylinder(
    7, 6, align=(Align.CENTER, Align.CENTER, Align.MIN)
)

result = body
