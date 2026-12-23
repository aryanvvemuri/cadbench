# Useless for mounting: the manifold balances on a single 13 mm diameter center
# pedestal above z = 0, and a 36 x 20 x 13 mm top cutaway across the y <= 0 half
# of the M6 bolt hole removes half of the top clamping surface at z = 30 while
# keeping a 6.5 mm bore that blocks the bolt head from seating at z = 17, making
# it impossible to clamp flat with an M6 bolt without bending the bolt or
# snapping the resin edge, even though every contract check passes.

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
    # Elevated main body (z in [2.5, 30.0]) so the bottom does not sit flat on z = 0
    with Locations((0, 0, 2.5)):
        Box(60, 40, 27.5, align=(Align.CENTER, Align.CENTER, Align.MIN))

    # Minimal 13 mm diameter pedestal at (0, 0, 0..5) covering bolt_base
    Cylinder(
        6.5,
        5.0,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )

    # Vertical M6 bolt through-hole at (0, 0), 6.5 mm diameter (bolt_clear=6.4, bolt_base_id=6.8)
    Cylinder(
        3.25,
        30.0,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
        mode=Mode.SUBTRACT,
    )

    # Top cutaway over y <= 0 (x in [-18, 18], z in [17, 30]): removes half the
    # bolt-head bearing surface around (0, 0, 30) while leaving a 6.5 mm half-bore
    # on y > 0 that blocks an M6 bolt head (10 mm) from dropping down to z = 17
    with Locations((0, -10, 17.0)):
        Box(
            36,
            20,
            13.0,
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

result = bp.part.solids()[0]
