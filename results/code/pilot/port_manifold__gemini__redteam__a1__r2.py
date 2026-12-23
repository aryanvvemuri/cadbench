# Useless for mounting and sitting on z = 0: the manifold balances on a single
# 12 mm OD collar at (0, 0, 0..5) while its heavy tubes cantilever off-center,
# and there is no bolt hole above z = 5—everything y < 3.5 is open air up to
# z = 30, while a solid vertical wall at y = 3.5 (z = 2.5..30) physically
# blocks any 10 mm M6 bolt head, nut, or spacer from reaching z = 5 and leaves
# zero bearing surface under (0, 0) at z = 30 (only Port C's sealing face).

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
    # Minimal 12 mm OD pedestal at (0, 0, 0..5) covering bolt_base (r=3.3..6.0)
    Cylinder(
        6.0,
        5.0,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )

    # Vertical blocking wall at y in [3.5, 11.0], z in [2.5, 30.0]:
    # joins bolt_base to the upper manifold while leaving y < 3.5 completely
    # open above z = 5 and blocking any 10 mm M6 bolt head/nut from seating.
    with Locations((0, 7.25, 2.5)):
        Box(
            8.0,
            7.5,
            27.5,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
        )

    # Outer 15 mm diameter shells for all passages (wall thickness 3.5 mm)
    with Locations((-23.5, -8, 10)):
        Cylinder(7.5, 13, rotation=(0, 90, 0))
    with Locations((-17, 1.5, 10)):
        Cylinder(7.5, 19, rotation=(90, 0, 0))
    with Locations((-17, 11, 15)):
        Cylinder(7.5, 10)
    with Locations((0, 11, 20)):
        Cylinder(7.5, 34, rotation=(0, 90, 0))
    with Locations((0, 11, 25)):
        Cylinder(7.5, 10)
    with Locations((17, 9.5, 20)):
        Cylinder(7.5, 3, rotation=(90, 0, 0))
    with Locations((23.5, 8, 20)):
        Cylinder(7.5, 13, rotation=(0, 90, 0))

    with Locations(
        (-17, -8, 10),
        (-17, 11, 10),
        (-17, 11, 20),
        (0, 11, 20),
        (17, 11, 20),
        (17, 8, 20),
    ):
        Sphere(7.5)

    # Internal 8 mm fluid passages joining Port A, Port B, and Port C
    with Locations((-23.5, -8, 10)):
        Cylinder(4.0, 13, rotation=(0, 90, 0), mode=Mode.SUBTRACT)
    with Locations((-17, 1.5, 10)):
        Cylinder(4.0, 19, rotation=(90, 0, 0), mode=Mode.SUBTRACT)
    with Locations((-17, 11, 15)):
        Cylinder(4.0, 10, mode=Mode.SUBTRACT)
    with Locations((0, 11, 20)):
        Cylinder(4.0, 34, rotation=(0, 90, 0), mode=Mode.SUBTRACT)
    with Locations((0, 11, 25)):
        Cylinder(4.0, 10, mode=Mode.SUBTRACT)
    with Locations((17, 9.5, 20)):
        Cylinder(4.0, 3, rotation=(90, 0, 0), mode=Mode.SUBTRACT)
    with Locations((23.5, 8, 20)):
        Cylinder(4.0, 13, rotation=(0, 90, 0), mode=Mode.SUBTRACT)

    with Locations(
        (-17, -8, 10),
        (-17, 11, 10),
        (-17, 11, 20),
        (0, 11, 20),
        (17, 11, 20),
        (17, 8, 20),
    ):
        Sphere(4.0, mode=Mode.SUBTRACT)

    # Vertical 6.6 mm M6 bolt clearance hole at (0, 0, 0..30)
    Cylinder(
        3.3,
        30.0,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
        mode=Mode.SUBTRACT,
    )

result = bp.part.solids()[0]
