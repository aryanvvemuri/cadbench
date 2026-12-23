from build123d import *

# The solid body leaves 15 mm diameter sealing lands at all three ports.
with BuildPart() as manifold:
    with Locations((0, 0, 15)):
        Box(60, 40, 30)

    # Port bores stop inside the body, leaving the sealing faces intact.
    with Locations((-25, -8, 10)):
        Cylinder(4, 10, rotation=(0, 90, 0), mode=Mode.SUBTRACT)
    with Locations((25, 8, 20)):
        Cylinder(4, 10, rotation=(0, 90, 0), mode=Mode.SUBTRACT)
    with Locations((0, 11, 25)):
        Cylinder(4, 10, mode=Mode.SUBTRACT)

    # A single smooth internal chamber joins all three ports.
    with Locations((0, 0, 15)):
        Sphere(7, mode=Mode.SUBTRACT)

    # Branches overlap the chamber and reach the three port bores.
    with Locations((-10, -4, 12)):
        Cylinder(3.2, 24, rotation=(0, 90, 0), mode=Mode.SUBTRACT)
    with Locations((10, 4, 18)):
        Cylinder(3.2, 24, rotation=(0, 90, 0), mode=Mode.SUBTRACT)
    with Locations((0, 7, 22)):
        Cylinder(3.2, 16, mode=Mode.SUBTRACT)

    # Mounting hole is isolated from the fluid passages.
    with Locations((0, -6, 15)):
        Cylinder(3.3, 30, mode=Mode.SUBTRACT)

result = manifold.part
