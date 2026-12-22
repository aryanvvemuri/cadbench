"""Valid motor bracket 1: open-top U-cradle with swept twin legs and chevron base."""

from build123d import *

with BuildPart() as bp:
    # Chevron foot on z = 0..6 connecting both bolt pads to the front nose
    with BuildSketch(Plane.XY):
        with Locations((-25, 25), (25, 25)):
            Circle(7.5)
        with Locations((-25, 16), (25, 16)):
            Rectangle(15, 18)
        Polygon(
            (-30, 8),
            (-3, 1),
            (3, 1),
            (30, 8),
            (30, 17),
            (20, 17),
            (0, 11),
            (-20, 17),
            (-30, 17),
        )
    extrude(amount=6)

    # Open-top U-cradle motor plate on y = 0..6 (clear of shaft above z = 26, |x| < 9)
    with BuildSketch(Plane.XZ):
        with Locations((0, 21)):
            Rectangle(42, 10)
        with Locations((-15, 27.5), (15, 27.5)):
            Rectangle(12, 15)
        with Locations((-15, 35), (15, 35)):
            Circle(6)
    extrude(amount=-6)

    # Swept/lofted right leg from foot landing (25, 13, z=4) to cradle (15, 3.5, z=27)
    with BuildPart() as right_leg:
        with BuildSketch(Plane.XY.offset(4)):
            with Locations((25, 13)):
                RectangleRounded(12, 10, 2)
        with BuildSketch(Plane.XY.offset(27)):
            with Locations((15, 3.5)):
                RectangleRounded(12, 7, 2)
        loft()

    mirror(right_leg.part, about=Plane.YZ)

    # Cut M5 vertical bolt holes (5.5 mm dia) through foot
    with Locations(Plane.XY.offset(-1)):
        with Locations((-25, 25), (25, 25)):
            Cylinder(2.75, 8, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

    # Cut M4 horizontal screw holes (4.5 mm dia) through motor plate
    with Locations(Plane.XZ.offset(-7)):
        with Locations((-15, 35), (15, 35)):
            Cylinder(2.25, 8, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

result = bp.part
