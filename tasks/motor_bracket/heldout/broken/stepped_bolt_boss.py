"""Broken motor bracket (anti-checker): violates Requirement 3 (10 mm bolt head must land on a
flat surface around each M5 hole). A 3 mm step (z = 4.5 to z = 7.5, below z = 8 clearance) bisects
both bolt holes at y = 25, leaving no flat clamping surface while keeping z = 8..60 completely free."""

from build123d import *

with BuildPart() as bp:
    # Foot base z = 0..4.5
    with BuildSketch(Plane.XY):
        with Locations((0, 17)):
            RectangleRounded(70, 34, 4)
    extrude(amount=4.5)

    # Raised 3 mm step ending right across the bolt hole centers at y = 25 (z = 4.5..7.5 < 8)
    with BuildSketch(Plane.XY.offset(4.5)):
        with Locations((-25, 20), (25, 20)):
            Rectangle(14, 10)
    extrude(amount=3.0)

    # Motor plate y = 0..6, z = 0..44
    with BuildSketch(Plane.XZ):
        with Locations((0, 22)):
            Rectangle(44, 44)
    extrude(amount=-6)

    # Side gussets clear of bolt driver columns (at x = +/-18)
    for sx in (-18, 18):
        with BuildSketch(Plane.YZ.offset(sx - 2)):
            Polygon((4, 3), (20, 3), (20, 4.5), (6, 28), (4, 28))
        extrude(amount=4)

    # Shaft bore and M4 screw holes
    with Locations(Plane.XZ.offset(-7)):
        with Locations((0, 35)):
            Cylinder(8.0, 8, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
        with Locations((-15, 35), (15, 35)):
            Cylinder(2.25, 8, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

    # M5 bolt holes
    with Locations(Plane.XY.offset(-1)):
        with Locations((-25, 25), (25, 25)):
            Cylinder(2.75, 10, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

result = bp.part
