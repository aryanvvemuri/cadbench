from build123d import *

with BuildPart() as bracket:
    # Monolithic lower block: flat foot on z = 0, full-width base up to z = 26.5
    Box(70.0, 36.0, 26.5, align=(Align.CENTER, Align.MIN, Align.MIN))

    # Upper motor plate: back face flat on y = 0, thickness 7.0 mm (4..8 mm), top z = 48.0
    with Locations((0.0, 0.0, 25.5)):
        Box(70.0, 7.0, 22.5, align=(Align.CENTER, Align.MIN, Align.MIN))

    # Side buttresses reinforcing the upper plate outside the screw clearance zones
    for x_start in (-35.0, 21.0):
        with BuildSketch(Plane.YZ.offset(x_start)):
            Polygon(
                (6.0, 25.5),
                (18.0, 25.5),
                (18.0, 32.0),
                (7.0, 48.0),
                (6.0, 48.0),
                align=None,
            )
        extrude(amount=14.0)

    # M5 bolt holes (5.5 mm dia) and driver counterbores (12.0 mm dia > 11 mm) from z = 7.0 up
    with BuildSketch(Plane.XY.offset(-1.0)):
        with Locations((-25.0, 25.0), (25.0, 25.0)):
            Circle(2.75)
    extrude(amount=12.0, mode=Mode.SUBTRACT)

    with BuildSketch(Plane.XY.offset(7.0)):
        with Locations((-25.0, 25.0), (25.0, 25.0)):
            Circle(6.0)
    extrude(amount=55.0, mode=Mode.SUBTRACT)

    # Motor plate planes oriented with +Z pointing along global +Y
    y_back = Plane(origin=(0.0, -1.0, 35.0), x_dir=(1, 0, 0), z_dir=(0, 1, 0))
    y_plate_front = Plane(origin=(0.0, 7.0, 35.0), x_dir=(1, 0, 0), z_dir=(0, 1, 0))

    # M4 motor screw holes (4.5 mm dia) through the 7.0 mm plate
    with BuildSketch(y_back):
        with Locations((-15.0, 0.0), (15.0, 0.0)):
            Circle(2.25)
    extrude(amount=12.0, mode=Mode.SUBTRACT)

    # Motor screw driver clearances (8.6 mm dia > 8 mm) from y = 7.0 through y = 45
    with BuildSketch(y_plate_front):
        with Locations((-15.0, 0.0), (15.0, 0.0)):
            Circle(4.3)
    extrude(amount=40.0, mode=Mode.SUBTRACT)

    # Motor shaft and coupling clearance (14.6 mm dia > 14 mm) from y = 0 through y = 45
    with BuildSketch(y_back):
        Circle(7.3)
    extrude(amount=48.0, mode=Mode.SUBTRACT)

result = bracket.part.solids()[0]
