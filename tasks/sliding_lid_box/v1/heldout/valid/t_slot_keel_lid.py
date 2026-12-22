"""Valid sliding lid box 2: flush-top internal twin T-slot box with front drop apron."""

from build123d import *

with BuildPart() as box_bp:
    # Box floor z = 0..2.7
    with BuildSketch(Plane.XY):
        Rectangle(80, 50)
    extrude(amount=2.7)

    # Back wall (-x stop) x = -40..-32.6, z = 0..30
    with BuildSketch(Plane.XY):
        with Locations((-36.3, 0)):
            Rectangle(7.4, 50)
    extrude(amount=30.0)

    # Front wall (+x) x = 32.3..40, z = 0..20.5
    with BuildSketch(Plane.XY):
        with Locations((36.15, 0)):
            Rectangle(7.7, 50)
    extrude(amount=20.5)

    # Twin T-slot side channels along x = -33..40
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
    # T-flange lid sliding in channels with 0.3..0.4 mm clearance, x = -32.3..40.0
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

    # Flush front drop-apron at x = 33..40, y = -17.9..17.9, z = 21.0..24.6 (clears front & side walls)
    with BuildSketch(Plane.XY.offset(21.0)):
        with Locations((36.5, 0)):
            Rectangle(7.0, 35.8)
    extrude(amount=3.6)

result = {"box": box_bp.part, "lid": lid_bp.part}
