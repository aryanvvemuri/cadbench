from build123d import (
    Align,
    Box,
    BuildPart,
    Cylinder,
    Locations,
    Mode,
    Plane,
    Sphere,
    Vector,
)

# Overall bounding block: x in [-30, 30], y in [-20, 20], z in [0, 30]
length_x = 60.0
width_y = 40.0
height_z = 30.0

# Passage and mounting hole radii
r_port = 4.0       # 8.0 mm port and passage diameter (>= 6.0 mm everywhere)
r_junction = 4.05  # slightly larger spheres at vertices to avoid tangent cuts
r_bolt = 3.3       # 6.6 mm M6 mounting bolt through hole

# Port bend points and internal junction point (keeping >= 8 mm straight depth
# at every port, >= 4 mm sealing-face backing, and >= 2.5 mm walls everywhere)
p_a_bend = (-17.0, -8.0, 10.0)
p_b_bend = (17.0, 8.0, 20.0)
p_j = (0.0, 11.0, 14.0)

# Passage centerline segments (port openings extended 1 mm past outer faces)
segments = [
    ((-31.0, -8.0, 10.0), p_a_bend),  # Port A straight entry (+x)
    (p_a_bend, p_j),                  # Port A branch to junction
    ((31.0, 8.0, 20.0), p_b_bend),    # Port B straight entry (-x)
    (p_b_bend, p_j),                  # Port B branch to junction
    ((0.0, 11.0, 31.0), p_j),         # Port C straight entry (-z) to junction
]

with BuildPart() as manifold:
    Box(length_x, width_y, height_z, align=(Align.CENTER, Align.CENTER, Align.MIN))

    # Internal fluid passage cylinders
    for p1, p2 in segments:
        v1 = Vector(*p1)
        v2 = Vector(*p2)
        diff = v2 - v1
        with Locations(Plane(origin=v1, z_dir=diff).location):
            Cylinder(
                radius=r_port,
                height=diff.length,
                align=(Align.CENTER, Align.CENTER, Align.MIN),
                mode=Mode.SUBTRACT,
            )

    # Smooth spherical junctions at bends and main three-way node
    with Locations(p_a_bend, p_b_bend, p_j):
        Sphere(radius=r_junction, mode=Mode.SUBTRACT)

    # Vertical M6 through hole at (0, -6), bolt head seats on flat top face z = 30
    with Locations((0.0, -6.0, -1.0)):
        Cylinder(
            radius=r_bolt,
            height=height_z + 2.0,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
            mode=Mode.SUBTRACT,
        )

result = manifold.part
