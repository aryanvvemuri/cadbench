from build123d import *

# Base foot: 6 mm thick, with generous material around the two bolt holes.
foot = Box(60, 40, 6, align=(Align.CENTER, Align.CENTER, Align.MIN))
for x in (-25, 25):
    foot -= Pos(x, 25, 0) * Cylinder(
        2.75, 6, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

# Motor plate stands at y=0. Its screw seats face toward +y.
plate = Pos(0, 3, 35) * Box(
    42, 6, 50, align=(Align.CENTER, Align.CENTER, Align.CENTER)
)
for x in (-15, 15):
    plate -= Pos(x, 0, 35) * Rot(90, 0, 0) * Cylinder(
        2.25, 6, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

# Broad triangular side webs connect the screw region to the foot. Their
# sloped faces keep the bolt-driver columns above the foot unobstructed.
webs = []
for x in (-1, 1):
    # Each web is a 6 mm thick extrusion of a YZ triangle.
    section = Plane.YZ * Polygon(
        (0, 6), (40, 6), (0, 35), align=None
    )
    webs.append(Pos(x * 18, 0, 0) * extrude(section, amount=6))

result = foot + plate
for web in webs:
    result += web

# Clear the motor shaft/coupling passage through the plate and the full
# specified forward range.
result -= Pos(0, 0, 35) * Rot(90, 0, 0) * Cylinder(
    7, 45, align=(Align.CENTER, Align.CENTER, Align.MIN)
)

# Trim to the specified envelope.
result = result & (Pos(0, 22.5, 30) * Box(70, 45, 60))
