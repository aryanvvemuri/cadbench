"""Broken sliding lid box (anti-checker): violates Requirement 7 (+z retention in x > 0 half).
The box overhang lips only exist for x < -2.0, so a rigid +1 mm z-translation test of the whole
lid still hits the box, yet the front half (x > 0) has zero +z retention and lifts right up."""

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

    # Full-length side walls up to z = 24.0 (and outer wall y = 23..25 up to z = 30)
    with BuildSketch(Plane.YZ.offset(-33.0)):
        Polygon((18.3, 2.0), (25.0, 2.0), (25.0, 30.0), (23.0, 30.0), (23.0, 24.0), (18.3, 24.0))
        Polygon((-18.3, 2.0), (-18.3, 24.0), (-23.0, 24.0), (-23.0, 30.0), (-25.0, 30.0), (-25.0, 2.0))
    extrude(amount=73.0)

    # Overhang lips ONLY on the back half (x = -33..-2.0), leaving x > 0 completely unretained in +z
    with BuildSketch(Plane.XY.offset(27.5)):
        with Locations((-17.5, 22.75), (-17.5, -22.75)):
            Rectangle(31.0, 4.5)
    extrude(amount=2.5)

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

result = {"box": box_bp.part, "lid": lid_bp.part}
