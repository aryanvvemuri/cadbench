from build123d import (
    Align,
    Box,
    BuildPart,
    Cylinder,
    Location,
    Locations,
    Mode,
    Plane,
    Sphere,
    Vector,
)

PORT_RADIUS = 4.0
JOINT_RADIUS = 4.05
BOLT_RADIUS = 3.3

A0 = (-31.0, -8.0, 10.0)
A1 = (-17.0, -8.0, 10.0)
W1 = (-14.0, 11.0, 14.0)
J = (0.0, 11.0, 17.0)
C0 = (0.0, 11.0, 31.0)
W2 = (12.0, 11.0, 20.0)
B1 = (17.0, 8.0, 20.0)
B0 = (31.0, 8.0, 20.0)

PASSAGE_SEGMENTS = [
    (A0, A1),
    (A1, W1),
    (W1, J),
    (C0, J),
    (B0, B1),
    (B1, W2),
    (W2, J),
]

INTERNAL_JOINTS = [A1, W1, J, W2, B1]


def subtract_cylinder(p1: tuple[float, float, float], p2: tuple[float, float, float], radius: float) -> None:
    v1 = Vector(p1)
    v2 = Vector(p2)
    delta = v2 - v1
    plane = Plane(origin=v1, z_dir=delta)
    with Locations(plane.location):
        Cylinder(
            radius=radius,
            height=delta.length,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
            mode=Mode.SUBTRACT,
        )


with BuildPart() as manifold:
    Box(60.0, 40.0, 30.0, align=(Align.CENTER, Align.CENTER, Align.MIN))

    for start, end in PASSAGE_SEGMENTS:
        subtract_cylinder(start, end, PORT_RADIUS)

    for joint in INTERNAL_JOINTS:
        with Locations(Location(joint)):
            Sphere(radius=JOINT_RADIUS, mode=Mode.SUBTRACT)

    subtract_cylinder((0.0, 0.0, -1.0), (0.0, 0.0, 31.0), BOLT_RADIUS)

result = manifold.part.solid()
