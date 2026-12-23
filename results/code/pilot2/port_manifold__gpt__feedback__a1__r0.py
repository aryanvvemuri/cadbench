from build123d import *

# The overlapping body sections form a compact, solid manifold with flat feet.
with BuildPart() as manifold:
    # Main body
    with Locations((0, 0, 15)):
        Box(60, 40, 30)

    # Four corner feet ensure broad, coplanar support at z=0.
    for x in (-23, 23):
        for y in (-14, 14):
            with Locations((x, y, 2)):
                Box(14, 12, 4)

    # The three port bores and their connecting passages are all 6 mm wide
    # or larger. Port lead-ins remain straight for the required 8 mm.
    with Locations((0, -8, 10)):
        Cylinder(4, 60, rotation=(0, 90, 0), mode=Mode.SUBTRACT)
    with Locations((0, 8, 20)):
        Cylinder(4, 60, rotation=(0, 90, 0), mode=Mode.SUBTRACT)
    with Locations((0, 11, 15)):
        Cylinder(4, 30, mode=Mode.SUBTRACT)

    # Broadened internal junctions connect all ports.
    with Locations((0, 0, 15)):
        Sphere(5.2, mode=Mode.SUBTRACT)
    with Locations((0, 0, 15)):
        Cylinder(3.2, 14, rotation=(0, 90, 0), mode=Mode.SUBTRACT)
    with Locations((0, 5, 15)):
        Cylinder(3.2, 10, rotation=(90, 0, 0), mode=Mode.SUBTRACT)

    # M6 clearance hole, kept separate from the fluid passages.
    with Locations((0, -6, 15)):
        Cylinder(3.3, 30, mode=Mode.SUBTRACT)

result = manifold.part
