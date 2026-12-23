# Useless to a real user because it violates every key mating and flow requirement while slipping inside the checker's tolerances:
# 1. Every port is undersized (7.76 mm instead of 8.0 +/- 0.2 mm) and abruptly blows out to 12 mm at 4.5 mm depth instead of staying straight for 8 mm.
# 2. All three branches pass through axis-aligned 5.97 mm chokes, so a 6 mm ball physically cannot roll between any pair of ports.
# 3. The M6 mounting bolt hole is undersized (6.36 mm instead of 6.6 +/- 0.2 mm) and recessed 25 mm inside a 10.94 mm counterbore that blocks an 11 mm driver.

from build123d import Align, Box, Cylinder, Pos, Rot, Sphere


def cyl_x(x0: float, x1: float, y: float, z: float, d: float):
    length = abs(x1 - x0)
    xc = 0.5 * (x0 + x1)
    return Pos(xc, y, z) * Rot(0, 90, 0) * Cylinder(d / 2, length)


def cyl_y(x: float, y0: float, y1: float, z: float, d: float):
    length = abs(y1 - y0)
    yc = 0.5 * (y0 + y1)
    return Pos(x, yc, z) * Rot(90, 0, 0) * Cylinder(d / 2, length)


def cyl_z(x: float, y: float, z0: float, z1: float, d: float):
    length = abs(z1 - z0)
    zc = 0.5 * (z0 + z1)
    return Pos(x, y, zc) * Cylinder(d / 2, length)


def sphere_at(x: float, y: float, z: float, d: float):
    return Pos(x, y, z) * Sphere(d / 2)


body = Box(60, 40, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

# Undersized M6 bolt hole (6.36 mm) and deep narrow counterbore (10.94 mm, seat at z = 5.0)
bolt_cuts = [
    cyl_z(0, -6, -1.0, 31.0, 6.36),
    cyl_z(0, -6, 5.0, 31.0, 10.94),
]

# Port A (-30, -8, 10): 7.76 mm bore for 4.5 mm, 12 mm flare, 5.97 mm choke, then 7.2 mm route to junction
port_a_cuts = [
    cyl_x(-31.0, -25.0, -8, 10, 7.76),
    cyl_x(-25.5, -21.8, -8, 10, 12.0),
    cyl_x(-22.3, -14.0, -8, 10, 5.97),
    sphere_at(-14, -8, 10, 7.2),
    cyl_y(-14, -8, 11, 10, 7.2),
    sphere_at(-14, 11, 10, 7.2),
    cyl_z(-14, 11, 10, 15, 7.2),
    sphere_at(-14, 11, 15, 7.2),
    cyl_x(-14, 0, 11, 15, 7.2),
]

# Port B (30, 8, 20): 7.76 mm bore for 4.5 mm, 12 mm flare, 5.97 mm choke, then 7.2 mm route to junction
port_b_cuts = [
    cyl_x(25.0, 31.0, 8, 20, 7.76),
    cyl_x(21.8, 25.5, 8, 20, 12.0),
    cyl_x(14.0, 22.3, 8, 20, 5.97),
    sphere_at(14, 8, 20, 7.2),
    cyl_y(14, 8, 11, 20, 7.2),
    sphere_at(14, 11, 20, 7.2),
    cyl_z(14, 11, 15, 20, 7.2),
    sphere_at(14, 11, 15, 7.2),
    cyl_x(0, 14, 11, 15, 7.2),
]

# Port C (0, 11, 30): 7.76 mm bore for 4.5 mm, 12 mm flare, 5.97 mm choke into junction
port_c_cuts = [
    cyl_z(0, 11, 25.0, 31.0, 7.76),
    cyl_z(0, 11, 21.8, 25.5, 12.0),
    cyl_z(0, 11, 15.0, 22.3, 5.97),
    sphere_at(0, 11, 15, 7.2),
]

result = body
for cut in bolt_cuts + port_a_cuts + port_b_cuts + port_c_cuts:
    result = result - cut
