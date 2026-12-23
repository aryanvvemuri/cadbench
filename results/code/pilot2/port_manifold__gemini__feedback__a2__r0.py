from build123d import Align, Box, Cylinder, Location, Plane, Sphere, Vector


def cylinder_between(p1: Vector, p2: Vector, radius: float):
    delta = p2 - p1
    return Plane(origin=p1, z_dir=delta) * Cylinder(
        radius,
        delta.length,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )


# Main block: x in [-30, 30], y in [-20, 20], z in [0, 30]
body = Box(60.0, 40.0, 30.0, align=(Align.CENTER, Align.CENTER, Align.MIN))

# Port and passage parameters (mm)
port_radius = 4.0  # 8.0 mm diameter ports and internal passages

# Key centres along the passage network
# Each straight port runs cleanly past the required 8 mm depth before meeting its elbow sphere
a_open = Vector(-31.0, -8.0, 10.0)
a_in = Vector(-17.0, -8.0, 10.0)  # straight for 9 mm from x=-30 (sphere reaches x=-21)

b_open = Vector(31.0, 8.0, 20.0)
b_in = Vector(17.0, 8.0, 20.0)  # straight for 9 mm from x=30 (sphere reaches x=21)

c_open = Vector(0.0, 11.0, 31.0)
junction = Vector(0.0, 11.0, 14.0)  # straight for 12 mm from z=30 (sphere reaches z=18)

# Straight port bores
port_a = cylinder_between(a_open, a_in, port_radius)
port_b = cylinder_between(b_open, b_in, port_radius)
port_c = cylinder_between(c_open, junction, port_radius)

# Internal connecting passages (routed on the +y side of the bolt hole at x=0, y=-6)
passage_a = cylinder_between(a_in, junction, port_radius)
passage_b = cylinder_between(b_in, junction, port_radius)

# Spherical blends at elbow and junction vertices so an 8 mm ball fits everywhere
sphere_a = Location(a_in) * Sphere(port_radius)
sphere_b = Location(b_in) * Sphere(port_radius)
sphere_j = Location(junction) * Sphere(port_radius)

# M6 mounting bolt through hole and recessed head seat at z = 26
bolt_xy = (0.0, -6.0)
bolt_radius = 3.3  # 6.6 mm diameter through hole
spotface_radius = 6.0  # 12.0 mm flat face (clears 10 mm head & 11 mm driver column)
bolt_seat_z = 26.0

bolt_hole = cylinder_between(
    Vector(bolt_xy[0], bolt_xy[1], -1.0),
    Vector(bolt_xy[0], bolt_xy[1], 31.0),
    bolt_radius,
)
bolt_spotface = cylinder_between(
    Vector(bolt_xy[0], bolt_xy[1], bolt_seat_z),
    Vector(bolt_xy[0], bolt_xy[1], 31.0),
    spotface_radius,
)

# Subtract internal fluid network and mounting bolt features
result = (
    body
    - port_a
    - port_b
    - port_c
    - passage_a
    - passage_b
    - sphere_a
    - sphere_b
    - sphere_j
    - bolt_hole
    - bolt_spotface
)
