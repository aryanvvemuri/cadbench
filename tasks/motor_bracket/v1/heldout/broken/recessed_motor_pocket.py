"""Broken motor bracket (anti-checker): violates Requirement 4 (motor plate must touch y = 0
around the M4 screws and have solid material around each hole over the first 4 mm from y = 0).
Circular 11 mm diameter recesses, 1.5 mm deep, are cut into the y = 0 back face around (+/-15, 35)
while the plate extends to y = 7.5 so thickness at the screws remains 6 mm and y.min == 0."""

from build123d import *

with BuildPart() as bp:
    # Foot z = 0..6
    with BuildSketch(Plane.XY):
        with Locations((0, 17)):
            RectangleRounded(70, 34, 4)
    extrude(amount=6)

    # Motor plate y = 0..7.5, z = 0..44
    with BuildSketch(Plane.XZ):
        with Locations((0, 22)):
            Rectangle(44, 44)
    extrude(amount=-7.5)

    # Side gussets clear of bolt driver columns (at x = +/-19)
    for sx in (-19, 19):
        with BuildSketch(Plane.YZ.offset(sx - 2)):
            Polygon((5, 4), (20, 4), (20, 6), (7.5, 28), (5, 28))
        extrude(amount=4)

    # Shaft bore and M4 screw holes
    with Locations(Plane.XZ.offset(-8.5)):
        with Locations((0, 35)):
            Cylinder(8.0, 9.5, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
        with Locations((-15, 35), (15, 35)):
            Cylinder(2.25, 9.5, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

    # Back-face pockets at y = 0..1.5 around both M4 screws
    with Locations(Plane.XZ.offset(-1.5)):
        with Locations((-15, 35), (15, 35)):
            Cylinder(5.5, 2.5, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

    # M5 bolt holes
    with Locations(Plane.XY.offset(-1)):
        with Locations((-25, 25), (25, 25)):
            Cylinder(2.75, 8, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

result = bp.part
