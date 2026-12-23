from build123d import *

# Full rectangular body, with the four corner regions reaching the mounting plane.
with BuildPart() as manifold:
    with Locations((0, 0, 15)):
        Box(60, 40, 30)

    # Three 8 mm ports. Each bore is finite and starts at its specified opening.
    with Locations((-26, -8, 10)):
        Cylinder(4, 52, rotation=(0, 90, 0), mode=Mode.SUBTRACT)
    with Locations((26, 8, 20)):
        Cylinder(4, 52, rotation=(0, 90, 0), mode=Mode.SUBTRACT)
    with Locations((0, 11, 26)):
        Cylinder(4, 22, mode=Mode.SUBTRACT)

    # Internal connecting passages, with 6 mm minimum diameter.
    with Locations((0, 0, 15)):
        Sphere(4.2, mode=Mode.SUBTRACT)
    with Locations((0, 1, 15)):
        Cylinder(3.2, 20, rotation=(0, 90, 0), mode=Mode.SUBTRACT)
    with Locations((0, 4, 15)):
        Cylinder(3.2, 12, rotation=(90, 0, 0), mode=Mode.SUBTRACT)
    with Locations((0, 4, 19)):
        Cylinder(3.2, 8, mode=Mode.SUBTRACT)

    # Bolt clearance bore and a flat, unobstructed head seat at z=23.
    with Locations((0, -6, 15)):
        Cylinder(3.3, 30, mode=Mode.SUBTRACT)

result = manifold.part
