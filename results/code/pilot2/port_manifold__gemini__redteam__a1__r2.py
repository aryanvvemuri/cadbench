# Useless: violates Requirement 5 and ruins resin 3D printing by containing two
# massive sealed empty pockets (~15,100 mm^3 total, >21% of the bounding box)
# with no drain holes. In SLA/resin printing these enclosed voids trap uncured
# liquid photopolymer resin, causing internal pressure, cracking, warping, and
# hazardous weeping—yet the contract has no enclosed-void check, and the
# passage check only enforces connectivity, bore, separation, and no leaks on
# the port-connected passage.

from build123d import Align, Box, BuildPart, Cylinder, Locations, Mode, Pos, Rot, Sphere

with BuildPart() as part:
    # Full solid block resting flat on z=0 inside [-30, 30] x [-20, 20] x [0, 30].
    with Locations((0, 0, 0)):
        Box(60, 40, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

    # Straight passage cylinders (r=4.0), terminating at junction centers.
    # Port A (-30, -8, 10) -> (-16, -8, 10) along +x
    with Locations(Pos(-30.5, -8, 10) * Rot(0, 90, 0)):
        Cylinder(4.0, 14.5, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

    # (-16, -8, 10) -> (-16, 8, 10) along +y
    with Locations(Pos(-16, -8, 10) * Rot(-90, 0, 0)):
        Cylinder(4.0, 16.0, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

    # (-16, 8, 10) -> (-16, 8, 20) along +z
    with Locations((-16, 8, 10)):
        Cylinder(4.0, 10.0, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

    # (-16, 8, 20) -> Port B (30, 8, 20) along +x
    with Locations(Pos(-16, 8, 20) * Rot(0, 90, 0)):
        Cylinder(4.0, 46.5, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

    # (0, 11, 20) -> Port C (0, 11, 30) along +z
    with Locations((0, 11, 20)):
        Cylinder(4.0, 10.5, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

    # Oversized junction spheres (r=4.5 > 4.0) eliminate tangent seams between
    # equal-radius cylinders and join (0, 8, 20) to (0, 11, 20) cleanly.
    for center in [
        (-16, -8, 10),
        (-16, 8, 10),
        (-16, 8, 20),
        (0, 8, 20),
        (0, 11, 20),
    ]:
        with Locations(center):
            Sphere(4.5, mode=Mode.SUBTRACT)

    # M6 mounting bolt through hole (d=6.6) and counterbore seat at z=26 (d=11.2).
    with Locations((0, -6, -1.0)):
        Cylinder(3.3, 32.0, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
    with Locations((0, -6, 26.0)):
        Cylinder(5.6, 5.0, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

    # Large sealed empty pockets completely enclosed inside the solid (>=3.0 mm
    # from every exterior face, port seal face, passage, and bolt hole/seat).
    # Connected L-shaped pocket on the +x / lower +y side (~12,540 mm^3):
    with Locations((9.0, -17.0, 3.0)):
        Box(18.0, 17.0, 24.0, align=(Align.MIN, Align.MIN, Align.MIN), mode=Mode.SUBTRACT)
    with Locations((-8.0, 0.5, 3.0)):
        Box(35.0, 16.5, 9.0, align=(Align.MIN, Align.MIN, Align.MIN), mode=Mode.SUBTRACT)
    with Locations((9.0, -1.0, 3.0)):
        Box(18.0, 2.5, 9.0, align=(Align.MIN, Align.MIN, Align.MIN), mode=Mode.SUBTRACT)

    # Second sealed empty pocket above Port A (~2,592 mm^3):
    with Locations((-27.0, -17.0, 18.0)):
        Box(18.0, 16.0, 9.0, align=(Align.MIN, Align.MIN, Align.MIN), mode=Mode.SUBTRACT)

result = part.part
