from build123d import Align, Box, Cylinder, Plane, Pos, Sphere, Vector


def pipe_segment(p1, p2, radius):
    v1 = Vector(*p1)
    v2 = Vector(*p2)
    diff = v2 - v1
    plane = Plane(origin=v1, z_dir=diff)
    return plane.location * Cylinder(
        radius,
        diff.length,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )


# Manifold envelope: x in [-30, 30], y in [-20, 20], z in [0, 30]
body = Box(60, 40, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

r_port = 4.0  # 8.0 mm passage/port diameter
r_bolt = 3.3  # 6.6 mm M6 clearance hole diameter

# Port entry extensions (overshoot outer faces by 1 mm for clean cuts)
a_out = (-31.0, -8.0, 10.0)
a_in = (-17.0, -8.0, 10.0)  # 13 mm straight along +x (> 8 mm)

b_out = (31.0, 8.0, 20.0)
b_in = (17.0, 8.0, 20.0)  # 13 mm straight along -x (> 8 mm)

c_out = (0.0, 11.0, 31.0)
junction = (0.0, 11.0, 15.0)  # 15 mm straight along -z (> 8 mm)

# Internal fluid passages and spherical bend/junction transitions
cuts = [
    pipe_segment(a_out, a_in, r_port),
    pipe_segment(b_out, b_in, r_port),
    pipe_segment(c_out, junction, r_port),
    pipe_segment(a_in, junction, r_port),
    pipe_segment(b_in, junction, r_port),
    Pos(*a_in) * Sphere(r_port),
    Pos(*b_in) * Sphere(r_port),
    Pos(*junction) * Sphere(r_port),
    # Vertical M6 bolt through-hole at (0, -6); head lands on flat top face z = 30
    Pos(0.0, -6.0, -1.0)
    * Cylinder(r_bolt, 32.0, align=(Align.CENTER, Align.CENTER, Align.MIN)),
]

result = body
for cut in cuts:
    result = result - cut
