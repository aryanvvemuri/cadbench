from build123d import *

with BuildPart() as bracket:
    # Base foot: flat on z = 0, 6 mm thick, wide enough for M5 bolts at (+/-25, 25)
    Box(68, 36, 6, align=(Align.CENTER, Align.MIN, Align.MIN))

    # Motor plate: back face flat on y = 0, 6 mm thick, up to z = 48
    Box(48, 6, 48, align=(Align.CENTER, Align.MIN, Align.MIN))

    # Main symmetric gusset blocks clear of shaft, M4 driver, and M5 driver zones
    with Locations(Pos(11.5, 0, 0), Pos(-24.0, 0, 0)):
        Box(12.5, 19.0, 30.0, align=(Align.MIN, Align.MIN, Align.MIN))

    # Lower inner gusset extensions reaching forward onto the foot
    with Locations(Pos(11.5, 0, 0), Pos(-18.5, 0, 0)):
        Box(7.0, 34.0, 18.0, align=(Align.MIN, Align.MIN, Align.MIN))

    # Upper outer flanges supporting the motor plate up to z = 48
    with Locations(Pos(19.5, 0, 0), Pos(-24.0, 0, 0)):
        Box(4.5, 14.0, 48.0, align=(Align.MIN, Align.MIN, Align.MIN))

    # Vertical M5 bolt holes (5.5 mm diameter) at (-25, 25) and (25, 25)
    with Locations(Pos(-25, 25, 3), Pos(25, 25, 3)):
        Cylinder(radius=2.75, height=10, mode=Mode.SUBTRACT)

    # Horizontal M4 motor screw holes (4.5 mm diameter) at (-15, 35) and (15, 35)
    with Locations(
        Pos(-15, 3, 35) * Rot(90, 0, 0),
        Pos(15, 3, 35) * Rot(90, 0, 0),
    ):
        Cylinder(radius=2.25, height=10, mode=Mode.SUBTRACT)

    # Motor shaft and coupling clearance bore (15 mm diameter) at (0, 35)
    with Locations(Pos(0, 3, 35) * Rot(90, 0, 0)):
        Cylinder(radius=7.5, height=10, mode=Mode.SUBTRACT)

result = bracket.part
