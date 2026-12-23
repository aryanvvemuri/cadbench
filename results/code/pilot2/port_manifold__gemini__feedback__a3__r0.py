from build123d import (
    Align,
    Box,
    BuildPart,
    BuildSketch,
    Circle,
    Cylinder,
    Locations,
    Mode,
    Plane,
    Sphere,
    Vector,
    extrude,
)

# Manifold envelope: x in [-30, 30], y in [-20, 20], z in [0, 30]
PASSAGE_R = 4.0  # 8.0 mm diameter ports and internal passages
JUNCTION_R = 4.05  # Slight radius bump avoids tangent boolean seams at bends

BOLT_X = 0.0
BOLT_Y = -6.0
BOLT_R = 3.3  # 6.6 mm diameter through-hole for M6 bolt
CBORE_R = 6.0  # 12.0 mm diameter counterbore (clears 11 mm driver column)
CBORE_Z = 25.0  # Flat landing face for 10 mm bolt head, strictly in (5, 30)

# Passage centerline vertices (outer ends overshoot exterior faces by 1 mm)
A0 = (-31.0, -8.0, 10.0)
A1 = (-16.0, -8.0, 10.0)  # Port A stays straight past x = -20.05 (9.95 mm deep)
A2 = (-16.0, 11.0, 15.0)
J = (0.0, 11.0, 15.0)  # Central junction directly beneath Port C
B1 = (16.0, 8.0, 20.0)  # Port B stays straight past x = 20.05 (9.95 mm deep)
B0 = (31.0, 8.0, 20.0)
C0 = (0.0, 11.0, 31.0)  # Port C stays straight past z = 19.05 (10.95 mm deep)

segments = [
    (A0, A1),
    (A1, A2),
    (A2, J),
    (B0, B1),
    (B1, J),
    (C0, J),
]
junctions = [A1, A2, J, B1]

with BuildPart() as manifold:
    # Main solid body resting flat on z = 0
    Box(60.0, 40.0, 30.0, align=(Align.CENTER, Align.CENTER, Align.MIN))

    # Internal passage segments
    for p1, p2 in segments:
        v1 = Vector(p1)
        v2 = Vector(p2)
        direction = v2 - v1
        plane = Plane(origin=v1, z_dir=direction.normalized())
        with BuildSketch(plane):
            Circle(PASSAGE_R)
        extrude(amount=direction.length, mode=Mode.SUBTRACT)

    # Spherical junctions keep every bend at least 8 mm wide (clears a 6 mm ball)
    for pt in junctions:
        with Locations(pt):
            Sphere(JUNCTION_R, mode=Mode.SUBTRACT)

    # Vertical M6 bolt through-hole (overshoot bottom and top)
    with Locations((BOLT_X, BOLT_Y, -1.0)):
        Cylinder(
            radius=BOLT_R,
            height=32.0,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
            mode=Mode.SUBTRACT,
        )

    # Counterbore leaving a flat head-seating face at z = CBORE_Z
    with Locations((BOLT_X, BOLT_Y, CBORE_Z)):
        Cylinder(
            radius=CBORE_R,
            height=31.0 - CBORE_Z,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
            mode=Mode.SUBTRACT,
        )

result = manifold.part
