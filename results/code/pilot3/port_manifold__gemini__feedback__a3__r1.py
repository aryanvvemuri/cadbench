from build123d import (
    Align,
    Box,
    BuildPart,
    Cylinder,
    Locations,
    Mode,
    Plane,
    Vector,
)

# Overall bounding block: x in [-30, 30], y in [-20, 20], z in [0, 30]
length_x = 60.0
width_y = 40.0
height_z = 30.0

# Strictly nested passage radii so every junction is a clean, exact 90-degree
# cylinder-to-cylinder intersection with zero equal-radius or near-tangent cuts
# and no degenerate sphere poles.
r_port = 4.0   # 8.0 mm port diameter (Ports A, B, C)
r_mid = 4.5    # 9.0 mm connector diameter (Connectors A, B)
r_main = 5.0   # 10.0 mm main horizontal gallery diameter
r_bolt = 3.3   # 6.6 mm M6 mounting bolt through hole

# Main horizontal gallery along X at y = 11, z = 8 (x from -20 to +20)
# - Wall to z = 0: 8 - 5 = 3.0 mm (>= 2.5 mm)
# - Wall to y = 20: 20 - (11 + 5) = 4.0 mm (>= 2.5 mm)
# - Wall to x = +-30: 10.0 mm (>= 2.5 mm)
# - Wall to bolt hole (0, -6): 17 - 5.0 - 3.3 = 8.7 mm (>= 2.5 mm)
# - Wall to Port B (y = 8, z = 20, r = 4): sqrt(3^2 + 12^2) - 9 = 3.37 mm (>= 2.5 mm)
gallery_y = 11.0
gallery_z = 8.0
gallery_half_len = 20.0
conn_x = 14.0
end_ext = 5.0  # clears the r = 4.0 port cylinder by 1.0 mm past its outer wall

# Port A bend axis point (x = -14) to main gallery axis point
p_a1 = Vector(-conn_x, -8.0, 10.0)
p_a2 = Vector(-conn_x, gallery_y, gallery_z)
u_a = (p_a2 - p_a1).normalized()
start_a = p_a1 - u_a * end_ext
len_a = (p_a2 - start_a).length

# Port B bend axis point (x = +14) to main gallery axis point
p_b1 = Vector(conn_x, 8.0, 20.0)
p_b2 = Vector(conn_x, gallery_y, gallery_z)
u_b = (p_b2 - p_b1).normalized()
start_b = p_b1 - u_b * end_ext
len_b = (p_b2 - start_b).length

# Cylinders defined as (origin, x_dir, z_dir, radius, height)
# Explicit x_dir keeps every cylindrical seam edge away from neighboring cuts.
cut_cylinders = [
    # Main horizontal gallery along +x (seam on untouched +y back side)
    (
        Vector(-gallery_half_len, gallery_y, gallery_z),
        Vector(0.0, 1.0, 0.0),
        Vector(1.0, 0.0, 0.0),
        r_main,
        2.0 * gallery_half_len,
    ),
    # Connector A in YZ plane at x = -14 (seam on untouched +x side)
    (start_a, Vector(1.0, 0.0, 0.0), u_a, r_mid, len_a),
    # Connector B in YZ plane at x = +14 (seam on untouched -x side)
    (start_b, Vector(-1.0, 0.0, 0.0), u_b, r_mid, len_b),
    # Port A straight entry along +x: 11.5 mm straight before Connector A
    (
        Vector(-31.0, -8.0, 10.0),
        Vector(0.0, 0.0, 1.0),
        Vector(1.0, 0.0, 0.0),
        r_port,
        31.0 - conn_x,
    ),
    # Port B straight entry along -x: 11.5 mm straight before Connector B
    (
        Vector(31.0, 8.0, 20.0),
        Vector(0.0, 0.0, 1.0),
        Vector(-1.0, 0.0, 0.0),
        r_port,
        31.0 - conn_x,
    ),
    # Port C straight entry along -z: 17.0 mm straight before Main Gallery
    (
        Vector(0.0, gallery_y, 31.0),
        Vector(0.0, 1.0, 0.0),
        Vector(0.0, 0.0, -1.0),
        r_port,
        31.0 - gallery_z,
    ),
    # Vertical M6 bolt through hole at (0, -6), bolt head lands on z = 30
    (
        Vector(0.0, -6.0, -1.0),
        Vector(1.0, 0.0, 0.0),
        Vector(0.0, 0.0, 1.0),
        r_bolt,
        height_z + 2.0,
    ),
]

with BuildPart() as manifold:
    Box(length_x, width_y, height_z, align=(Align.CENTER, Align.CENTER, Align.MIN))

    for origin, x_dir, z_dir, radius, height in cut_cylinders:
        plane = Plane(origin=origin, x_dir=x_dir, z_dir=z_dir)
        with Locations(plane.location):
            Cylinder(
                radius=radius,
                height=height,
                align=(Align.CENTER, Align.CENTER, Align.MIN),
                mode=Mode.SUBTRACT,
            )

result = manifold.part
