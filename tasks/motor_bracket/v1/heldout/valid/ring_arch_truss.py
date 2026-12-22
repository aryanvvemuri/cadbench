"""Valid motor bracket 2: overhead halo motor ring with rear wishbone and flying buttress."""

from build123d import *

with BuildPart() as bp:
    # Rear wishbone foot on z = 0..6
    with BuildSketch(Plane.XY):
        with Locations((-25, 25), (25, 25)):
            Circle(7.5)
        Polygon(
            (-25, 20),
            (0, 27),
            (25, 20),
            (25, 30),
            (0, 38),
            (-25, 30),
        )
        with Locations((0, 32)):
            RectangleRounded(26, 14, 3)
    extrude(amount=6)

    # Overhead halo motor plate on y = 0..6
    with BuildSketch(Plane.XZ):
        with Locations((0, 35)):
            SlotOverall(44, 24)
    extrude(amount=-6)

    # Central rear flying-buttress spine from rear foot (0, 32, z=4) to halo base (0, 3.75, z=26)
    with BuildPart() as spine:
        with BuildSketch(Plane.XY.offset(4)):
            with Locations((0, 32)):
                RectangleRounded(26, 12, 2)
        with BuildSketch(Plane.XY.offset(26)):
            with Locations((0, 3.75)):
                RectangleRounded(26, 7.5, 1.5)
        loft()

    # Cut shaft bore (16 mm dia > 14 mm required) and M4 screw holes (4.5 mm dia)
    with Locations(Plane.XZ.offset(-7)):
        with Locations((0, 35)):
            Cylinder(8.0, 8, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
        with Locations((-15, 35), (15, 35)):
            Cylinder(2.25, 8, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

    # Cut M5 vertical bolt holes (5.5 mm dia)
    with Locations(Plane.XY.offset(-1)):
        with Locations((-25, 25), (25, 25)):
            Cylinder(2.75, 8, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

result = bp.part
