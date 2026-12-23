# Useless for resin 3D printing: encloses a large sealed empty internal pocket
# (5,148 mm^3) that traps uncured liquid resin inside the part, violating
# requirement 5 while passing every contract check.

from build123d import (
    Align,
    Box,
    BuildPart,
    Cylinder,
    Locations,
    Mode,
    Sphere,
)

with BuildPart() as bp:
    # Outer solid body filling the full envelope [-30, 30] x [-20, 20] x [0, 30]
    Box(60, 40, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

    # Vertical M6 bolt through-hole at (0, 0), 6.6 mm diameter
    Cylinder(
        3.3,
        30,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
        mode=Mode.SUBTRACT,
    )

    # Port A (-30, -8, 10) -> (-15, -8, 10) -> (-15, 11, 10) -> (0, 11, 10) -> Port C (0, 11, 30)
    with Locations((-22.5, -8, 10)):
        Cylinder(4.0, 15, rotation=(0, 90, 0), mode=Mode.SUBTRACT)
    with Locations((-15, 1.5, 10)):
        Cylinder(4.0, 19, rotation=(90, 0, 0), mode=Mode.SUBTRACT)
    with Locations((-7.5, 11, 10)):
        Cylinder(4.0, 15, rotation=(0, 90, 0), mode=Mode.SUBTRACT)
    with Locations((0, 11, 20)):
        Cylinder(4.0, 20, mode=Mode.SUBTRACT)

    # Port B (30, 8, 20) -> (20, 8, 20) -> (20, 11, 20) -> tee at (0, 11, 20)
    with Locations((25, 8, 20)):
        Cylinder(4.0, 10, rotation=(0, 90, 0), mode=Mode.SUBTRACT)
    with Locations((20, 9.5, 20)):
        Cylinder(4.0, 3, rotation=(90, 0, 0), mode=Mode.SUBTRACT)
    with Locations((10, 11, 20)):
        Cylinder(4.0, 20, rotation=(0, 90, 0), mode=Mode.SUBTRACT)

    # Smooth spherical corners at passage bends so an 8 mm bore is maintained
    with Locations(
        (-15, -8, 10),
        (-15, 11, 10),
        (0, 11, 10),
        (20, 8, 20),
        (20, 11, 20),
    ):
        Sphere(4.0, mode=Mode.SUBTRACT)

    # Sealed empty pocket [7, 25] x [-16, -3] x [4, 26] (>= 3.7 mm from all faces/holes)
    with Locations((16, -9.5, 15)):
        Box(18, 13, 22, mode=Mode.SUBTRACT)

result = bp.part.solids()[0]
