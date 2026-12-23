from build123d import *

with BuildPart() as bracket:
    # Base foot: x in [-34.9, 34.9], y in [0, 35], z in [0, 6]
    Box(69.8, 35, 6, align=(Align.CENTER, Align.MIN, Align.MIN))

    # Motor plate: x in [-34.9, 34.9], y in [0, 6], z in [0, 48]
    Box(69.8, 6, 48, align=(Align.CENTER, Align.MIN, Align.MIN))

    # Two inner stiffening ribs directly beneath the M4 screw zones
    # Clear of M4 screw columns (z <= 30 < 31) and M5 bolt columns (|x| <= 18.5 < 19.5)
    for x_start in (-18.5, 11.5):
        with BuildSketch(
            Plane(origin=(x_start, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
        ):
            with BuildLine():
                Polyline((5, 5), (32, 5), (32, 10), (12, 30), (5, 30), close=True)
            make_face()
        extrude(amount=7)

    # Two outer side walls connecting the motor plate to the foot
    # Clear of M5 bolt columns (|x| >= 31.0 > 30.5)
    for x_start in (-34.9, 31.0):
        with BuildSketch(
            Plane(origin=(x_start, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
        ):
            with BuildLine():
                Polyline((5, 5), (35, 5), (35, 10), (10, 48), (5, 48), close=True)
            make_face()
        extrude(amount=3.9)

    # Two vertical M5 bolt holes (5.5 mm diameter) through the foot at (-25, 25) and (25, 25)
    with BuildSketch(Plane.XY):
        with Locations((-25, 25), (25, 25)):
            Circle(5.5 / 2)
    extrude(amount=8, both=True, mode=Mode.SUBTRACT)

    # Two M4 screw holes (4.5 mm diameter) at (+/-15, 35) and shaft bore (14.4 mm diameter) at (0, 35)
    with BuildSketch(Plane.XZ):
        with Locations((-15, 35), (15, 35)):
            Circle(4.5 / 2)
        with Locations((0, 35)):
            Circle(14.4 / 2)
    extrude(amount=8, both=True, mode=Mode.SUBTRACT)

result = bracket.part.solid()
