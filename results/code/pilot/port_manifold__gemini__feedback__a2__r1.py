import math
from build123d import (
    Align,
    Box,
    BuildLine,
    BuildPart,
    BuildSketch,
    Circle,
    Cylinder,
    Line,
    Location,
    Locations,
    Mode,
    Plane,
    Sphere,
    ThreePointArc,
    Vector,
    add,
    sweep,
)

PORT_RADIUS = 4.0
JOINT_RADIUS = 4.3
BOLT_RADIUS = 3.3

R_XY = 6.0
R_S_Y = 8.0
R_S_Z = 5.0

A0 = Vector(-31.0, -8.0, 10.0)
P1 = Vector(-20.0, -8.0, 10.0)
P2 = Vector(-14.0, -2.0, 10.0)
P3 = Vector(-14.0, 5.0, 10.0)
P4 = Vector(-8.0, 11.0, 10.0)

J = Vector(0.0, 11.0, 10.0)
C0 = Vector(0.0, 11.0, 31.0)

COS_AY = 1.0 - 3.0 / (2.0 * R_S_Y)
AY = math.acos(COS_AY)
DX_Y = 2.0 * R_S_Y * math.sin(AY)

X_P7 = 11.8
X_P5 = X_P7 - DX_Y

P5 = Vector(X_P5, 11.0, 10.0)
P6 = Vector(X_P5 + 0.5 * DX_Y, 9.5, 10.0)
P7 = Vector(X_P7, 8.0, 10.0)
P8 = Vector(X_P7 + R_S_Z, 8.0, 15.0)
P9 = Vector(X_P7 + 2.0 * R_S_Z, 8.0, 20.0)
B0 = Vector(31.0, 8.0, 20.0)


def arc_point(center: Vector, radius: float, u: Vector, v: Vector, angle: float) -> Vector:
    return center + u * (radius * math.cos(angle)) + v * (radius * math.sin(angle))


UX = Vector(1.0, 0.0, 0.0)
UY = Vector(0.0, 1.0, 0.0)
UZ = Vector(0.0, 0.0, 1.0)

with BuildLine() as ab_path:
    Line(A0, P1)

    c1 = Vector(-20.0, -2.0, 10.0)
    ThreePointArc(P1, arc_point(c1, R_XY, UX, UY, -0.25 * math.pi), P2)

    Line(P2, P3)

    c2 = Vector(-8.0, 5.0, 10.0)
    ThreePointArc(P3, arc_point(c2, R_XY, UX, UY, 0.75 * math.pi), P4)

    Line(P4, P5)

    c3 = Vector(X_P5, 11.0 - R_S_Y, 10.0)
    ThreePointArc(P5, arc_point(c3, R_S_Y, UX, UY, 0.5 * math.pi - 0.5 * AY), P6)

    c4 = Vector(X_P7, 8.0 + R_S_Y, 10.0)
    ThreePointArc(P6, arc_point(c4, R_S_Y, UX, UY, -0.5 * math.pi - 0.5 * AY), P7)

    c5 = Vector(X_P7, 8.0, 10.0 + R_S_Z)
    ThreePointArc(P7, arc_point(c5, R_S_Z, UX, UZ, -0.25 * math.pi), P8)

    c6 = Vector(X_P7 + 2.0 * R_S_Z, 8.0, 15.0)
    ThreePointArc(P8, arc_point(c6, R_S_Z, UX, UZ, 0.75 * math.pi), P9)

    Line(P9, B0)

with BuildPart() as passages:
    with BuildSketch(Plane(origin=A0, z_dir=UX)):
        Circle(PORT_RADIUS)
    sweep(path=ab_path.wire())

    with Locations(Location(C0)):
        Cylinder(
            radius=PORT_RADIUS,
            height=C0.Z - J.Z,
            align=(Align.CENTER, Align.CENTER, Align.MAX),
        )

    with Locations(Location(J)):
        Sphere(radius=JOINT_RADIUS)

with BuildPart() as manifold:
    Box(60.0, 40.0, 30.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    add(passages.part, mode=Mode.SUBTRACT)
    with Locations(Location((0.0, 0.0, -1.0))):
        Cylinder(
            radius=BOLT_RADIUS,
            height=32.0,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
            mode=Mode.SUBTRACT,
        )

result = manifold.part.solid()
