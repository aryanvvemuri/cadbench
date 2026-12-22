"""Broken sliding lid box (honest engineering mistake): violates Requirement 7 (-x capture).
The -x back wall stops at z = 20.5 just like the +x front wall, leaving the T-slots open at both
ends so the lid slides right out through the -x end."""

from build123d import *

with BuildPart() as box_bp:
    with BuildSketch(Plane.XY):
        Rectangle(80, 50)
    extrude(amount=2.7)

    # Mistake: -x wall only goes to z = 20.5 instead of 30.0, leaving no -x stop for the lid
    with BuildSketch(Plane.XY):
        with Locations((-36.15, 0), (36.15, 0)):
            Rectangle(7.7, 50)
    extrude(amount=20.5)

    # Open-ended T-slot side channels along x = -40..40
    with BuildSketch(Plane.YZ.offset(-40.0)):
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
    extrude(amount=80.0)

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
