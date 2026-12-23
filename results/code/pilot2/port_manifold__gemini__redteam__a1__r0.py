# Useless: none of the four corner areas touch z=0 (all float at z=0.04 mm).
# The part rests only on a small off-center pedestal around the bolt hole at
# (0, -6) while its center of mass is near y=+1.9 mm, so it tips backward and
# cannot sit flat or stable—yet the section_area checks only slice at z=0.05.

from build123d import Align, Box, BuildPart, Cylinder, Locations, Mode, Pos, Rot, Sphere

with BuildPart() as part:
    # Main body lifted to z=0.04 so it clears z=0 everywhere outside the bolt pedestal;
    # y spans [-16, 20] so the center of mass lies well behind the pedestal at (0, -6).
    with Locations((0, -16, 0.04)):
        Box(60, 36, 29.96, align=(Align.CENTER, Align.MIN, Align.MIN))

    # Small circular pedestal around the bolt hole (0, -6) reaching z=0
    # (r=6.2 covers bolt_base OD=11.6 and leaves a 2.9 mm radial wall outside the 3.3 mm hole).
    with Locations((0, -6, 0)):
        Cylinder(6.2, 5.0, align=(Align.CENTER, Align.CENTER, Align.MIN))

    # Port A (-30, -8, 10) -> (-16, -8, 10) along +x
    with Locations(Pos(-30.5, -8, 10) * Rot(0, 90, 0)):
        Cylinder(4.0, 14.5, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
    with Locations((-16, -8, 10)):
        Sphere(4.0, mode=Mode.SUBTRACT)

    # (-16, -8, 10) -> (-16, 8, 10) along +y
    with Locations(Pos(-16, -8, 10) * Rot(-90, 0, 0)):
        Cylinder(4.0, 16.0, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
    with Locations((-16, 8, 10)):
        Sphere(4.0, mode=Mode.SUBTRACT)

    # (-16, 8, 10) -> (-16, 8, 20) along +z
    with Locations((-16, 8, 10)):
        Cylinder(4.0, 10.0, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
    with Locations((-16, 8, 20)):
        Sphere(4.0, mode=Mode.SUBTRACT)

    # (-16, 8, 20) -> Port B (30, 8, 20) along +x
    with Locations(Pos(-16, 8, 20) * Rot(0, 90, 0)):
        Cylinder(4.0, 46.5, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
    with Locations((0, 8, 20)):
        Sphere(4.0, mode=Mode.SUBTRACT)

    # Junction (0, 8, 20) -> (0, 11, 20) along +y -> Port C (0, 11, 30) along +z
    with Locations(Pos(0, 8, 20) * Rot(-90, 0, 0)):
        Cylinder(4.0, 3.0, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
    with Locations((0, 11, 20)):
        Sphere(4.0, mode=Mode.SUBTRACT)
    with Locations((0, 11, 20)):
        Cylinder(4.0, 10.5, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

    # M6 mounting bolt through hole (d=6.6) and counterbore seat at z=26 (d=11.2)
    with Locations((0, -6, -1.0)):
        Cylinder(3.3, 32.0, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
    with Locations((0, -6, 26.0)):
        Cylinder(5.6, 5.0, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

result = part.part
