"""Broken motor bracket (anti-checker): violates Requirement 7 (load path >= 120 mm^2 from
z = 8 to z = 28). Two narrow 4x8 mm load-bearing columns (64 mm^2 total) carry all load, while
disconnected decoy fins (overlapping in Z without touching both ends) inflate every horizontal
slice to >= 184 mm^2."""

from build123d import *

with BuildPart() as bp:
    # Base foot z = 0..6
    with BuildSketch(Plane.XY):
        with Locations((0, 17)):
            RectangleRounded(70, 34, 4)
    extrude(amount=6)

    # Upper motor plate z = 24..44, y = 0..6
    with BuildSketch(Plane.XY.offset(24)):
        with Locations((0, 3)):
            Rectangle(44, 6)
    extrude(amount=20)

    # Real load-bearing neck: only two 4 x 8 mm posts (64 mm^2 total < 120 mm^2)
    with BuildSketch(Plane.XY.offset(4)):
        with Locations((-14, 4), (14, 4)):
            Rectangle(4, 8)
    extrude(amount=22)

    # Decoy 1: columns rising from foot (z = 4..22) stopping 2 mm short of motor plate
    with BuildSketch(Plane.XY.offset(4)):
        with Locations((-7, 15), (7, 15)):
            Rectangle(6, 10)
    extrude(amount=18)

    # Decoy 2: fins hanging down from motor plate (z = 12..26) stopping 6 mm above foot
    with BuildSketch(Plane.XY.offset(12)):
        with Locations((-7, 4), (7, 4)):
            Rectangle(6, 8)
        with Locations((-20, 3), (20, 3)):
            Rectangle(4, 6)
    extrude(amount=14)

    # Shaft bore and M4 screw holes
    with Locations(Plane.XZ.offset(-7)):
        with Locations((0, 35)):
            Cylinder(8.0, 8, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
        with Locations((-15, 35), (15, 35)):
            Cylinder(2.25, 8, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

    # M5 bolt holes
    with Locations(Plane.XY.offset(-1)):
        with Locations((-25, 25), (25, 25)):
            Cylinder(2.75, 8, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

result = bp.part
