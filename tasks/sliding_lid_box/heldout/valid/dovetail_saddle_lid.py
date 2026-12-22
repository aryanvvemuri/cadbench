"""Valid sliding lid box 1: external wrap-around 45-degree dovetail saddle lid."""

from build123d import *

with BuildPart() as box_bp:
    # Box floor z = 0..2.8
    with BuildSketch(Plane.XY):
        Rectangle(80, 40.6)
    extrude(amount=2.8)

    # Back wall (-x stop) x = -40..-32.6, z = 0..30
    with BuildSketch(Plane.XY):
        with Locations((-36.3, 0)):
            Rectangle(7.4, 45.0)
    extrude(amount=30.0)

    # Front wall (+x) x = 32.3..40, z = 0..20.4
    with BuildSketch(Plane.XY):
        with Locations((36.15, 0)):
            Rectangle(7.7, 40.6)
    extrude(amount=20.4)

    # External flared dovetail rails on both sides (x = -33..40)
    with BuildSketch(Plane.YZ.offset(-33.0)):
        Polygon(
            (18.3, 2.0),
            (20.3, 2.0),
            (20.3, 20.4),
            (22.5, 22.6),
            (22.5, 25.4),
            (18.3, 25.4),
        )
        Polygon(
            (-18.3, 2.0),
            (-18.3, 25.4),
            (-22.5, 25.4),
            (-22.5, 22.6),
            (-20.3, 20.4),
            (-20.3, 2.0),
        )
    extrude(amount=73.0)

with BuildPart() as lid_bp:
    # Wrap-around saddle lid with 0.3..0.4 mm closed clearance, x = -32.3..40.0
    with BuildSketch(Plane.YZ.offset(-32.3)):
        Polygon(
            (20.7, 18.4),
            (25.0, 18.4),
            (25.0, 29.7),
            (-25.0, 29.7),
            (-25.0, 18.4),
            (-20.7, 18.4),
            (-20.7, 20.4),
            (-22.9, 22.6),
            (-22.9, 25.7),
            (22.9, 25.7),
            (22.9, 22.6),
            (20.7, 20.4),
        )
    extrude(amount=72.3)

result = {"box": box_bp.part, "lid": lid_bp.part}
