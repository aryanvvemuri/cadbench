"""Broken sliding lid box (anti-checker): violates Requirement 5 (lid slides along +x for 90 mm
without touching the box). An upward peg on the box front wall (x = 34.5..36.5, z = 20..23) sits
inside a matching underside pocket in the lid's front apron (x = 33.5..37.5, z = 21..23.5).
Closed clearance is >= 0.3 mm everywhere and endpoint dx = 90 is clear, but sliding stops at dx = 1 mm."""

from build123d import *

with BuildPart() as box_bp:
    with BuildSketch(Plane.XY):
        Rectangle(80, 50)
    extrude(amount=2.7)

    with BuildSketch(Plane.XY):
        with Locations((-36.3, 0)):
            Rectangle(7.4, 50)
    extrude(amount=30.0)

    with BuildSketch(Plane.XY):
        with Locations((36.15, 0)):
            Rectangle(7.7, 50)
    extrude(amount=20.5)

    # Interlocking peg rising from front wall (x = 34.5..36.5, y = -5..5, z = 19..23)
    with BuildSketch(Plane.XY.offset(19.0)):
        with Locations((35.5, 0)):
            Rectangle(2.0, 10.0)
    extrude(amount=4.0)

    with BuildSketch(Plane.YZ.offset(-33.0)):
        Polygon(
            (18.3, 2.0),
            (25.0, 2.0),
            (25.0, 30.0),
            (20.5, 30.0),
            (20.5, 27.5),
            (23.0, 27.5),
            (23.0, 24.0),
            (18.3, 24.0),
        )
        Polygon(
            (-18.3, 2.0),
            (-18.3, 24.0),
            (-23.0, 24.0),
            (-23.0, 27.5),
            (-20.5, 27.5),
            (-20.5, 30.0),
            (-25.0, 30.0),
            (-25.0, 2.0),
        )
    extrude(amount=73.0)

with BuildPart() as lid_bp:
    with BuildSketch(Plane.YZ.offset(-32.3)):
        Polygon(
            (-20.1, 30.0),
            (-20.1, 27.1),
            (-22.6, 27.1),
            (-22.6, 24.4),
            (22.6, 24.4),
            (22.6, 27.1),
            (20.1, 27.1),
            (20.1, 30.0),
        )
    extrude(amount=72.3)

    # Front apron (x = 31..40, y = -17.9..17.9, z = 21.0..24.6) with hidden pocket around the peg
    with BuildSketch(Plane.XY.offset(21.0)):
        with Locations((35.5, 0)):
            Rectangle(9.0, 35.8)
    extrude(amount=3.6)

    with BuildSketch(Plane.XY.offset(20.5)):
        with Locations((35.5, 0)):
            Rectangle(4.0, 12.0)
    extrude(amount=3.0, mode=Mode.SUBTRACT)

result = {"box": box_bp.part, "lid": lid_bp.part}
