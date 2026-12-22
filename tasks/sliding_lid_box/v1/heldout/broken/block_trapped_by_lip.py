"""Broken sliding lid box (anti-checker): violates Requirement 3 (with the lid removed, the block
must lift straight up out of the box without touching it). Two inward-projecting lips at z = 21.5..24.0
intrude into |y| in [16.0, 18.3] above the z = 3..20 block space, so the block fits when closed
but is trapped vertically even after the lid slides off."""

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

    # T-slot side walls with inward-protruding neck lips at z = 21.5..24.0 (|y| >= 16.0)
    with BuildSketch(Plane.YZ.offset(-33.0)):
        Polygon(
            (18.3, 2.0),
            (25.0, 2.0),
            (25.0, 30.0),
            (20.5, 30.0),
            (20.5, 27.5),
            (23.0, 27.5),
            (23.0, 24.0),
            (16.0, 24.0),
            (16.0, 21.5),
            (18.3, 21.5),
        )
        Polygon(
            (-18.3, 2.0),
            (-18.3, 21.5),
            (-16.0, 21.5),
            (-16.0, 24.0),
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

result = {"box": box_bp.part, "lid": lid_bp.part}
