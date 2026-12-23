from build123d import *

# Foot and motor plate
foot = Box(70, 45, 6, align=(Align.CENTER, Align.MIN, Align.MIN))
plate = Pos(0, 0, 6) * Box(40, 6, 45, align=(Align.CENTER, Align.MIN, Align.MIN))

# Broad, tapered load paths connect the plate to the foot while staying clear
# of the shaft and the bolt and screw access columns.
gussets = []
for x0 in (-21, 15):
    profile = Plane.YZ * Polygon(
        (0, 6), (0, 51), (36, 6), align=None
    )
    gussets.append(Pos(x0, 0, 0) * extrude(profile, amount=6))

result = foot + plate
for gusset in gussets:
    result += gusset

# Vertical bolt holes
for x in (-25, 25):
    result -= Pos(x, 25, 0) * Cylinder(
        2.75, 6, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

# Motor screw holes through the plate
for x in (-15, 15):
    result -= Pos(x, 0, 35) * Rot(X=-90) * Cylinder(
        2.25, 6, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

# Shaft and coupling clearance
result -= Pos(0, 0, 35) * Rot(X=-90) * Cylinder(
    7, 45, align=(Align.CENTER, Align.CENTER, Align.MIN)
)

# Keep the specified bolt and driver columns clear above the foot.
for x in (-25, 25):
    result -= Pos(x, 25, 8) * Cylinder(
        5.5, 52, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

# Keep the screw and driver approach columns clear beyond the plate.
for x in (-15, 15):
    result -= Pos(x, 8, 35) * Rot(X=-90) * Cylinder(
        4, 37, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )
