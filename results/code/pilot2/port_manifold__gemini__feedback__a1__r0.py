from build123d import Align, Box, Cylinder, Plane, Pos, Sphere, Vector

# Dimensions (mm)
X_LEN = 60.0  # x in [-30, 30]
Y_LEN = 40.0  # y in [-20, 20]
Z_LEN = 30.0  # z in [0, 30]

R_PORT = 4.0     # 8.0 mm diameter ports
R_PASSAGE = 4.0  # 8.0 mm diameter internal passages (>= 6 mm everywhere)

R_BOLT = 3.3     # 6.6 mm diameter M6 clearance hole
R_CBORE = 6.0    # 12.0 mm diameter counterbore (> 10 mm head, > 11 mm clear column)
Z_SEAT = 26.0    # flat bolt-head landing face (between z = 5 and z = 30)
BOLT_XY = (0.0, -6.0)


def make_tube(p1, p2, radius):
    v1 = Vector(*p1)
    v2 = Vector(*p2)
    delta = v2 - v1
    plane = Plane(origin=v1, z_dir=delta.normalized())
    return plane.location * Cylinder(
        radius=radius,
        height=delta.length,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )


def make_ball(pt, radius):
    return Pos(*pt) * Sphere(radius)


# Outer body occupying x in [-30, 30], y in [-20, 20], z in [0, 30]
body = Box(X_LEN, Y_LEN, Z_LEN, align=(Align.CENTER, Align.CENTER, Align.MIN))

# Connected passage centerline vertices
# - Port A stays strictly straight from x = -30 to x = -21 (9 mm > 8 mm)
# - Port B stays strictly straight from x = 30 to x = 21 (9 mm > 8 mm)
# - Port C stays strictly straight from z = 30 to z = 20 (10 mm > 8 mm)
p_a_out = (-31.0, -8.0, 10.0)
p_a1 = (-17.0, -8.0, 10.0)
p_a2 = (-17.0, 8.0, 16.0)
p_b2 = (17.0, 8.0, 16.0)
p_b1 = (17.0, 8.0, 20.0)
p_b_out = (31.0, 8.0, 20.0)

p_c_out = (0.0, 11.0, 31.0)
p_c1 = (0.0, 11.0, 16.0)
p_j = (0.0, 8.0, 16.0)  # midpoint on p_a2 -> p_b2

# Build continuous Minkowski-style passage union (cylinders + vertex spheres)
passages = (
    make_tube(p_a_out, p_a1, R_PORT)
    + make_ball(p_a1, R_PASSAGE)
    + make_tube(p_a1, p_a2, R_PASSAGE)
    + make_ball(p_a2, R_PASSAGE)
    + make_tube(p_a2, p_b2, R_PASSAGE)
    + make_ball(p_b2, R_PASSAGE)
    + make_tube(p_b2, p_b1, R_PASSAGE)
    + make_ball(p_b1, R_PASSAGE)
    + make_tube(p_b1, p_b_out, R_PORT)
    + make_ball(p_j, R_PASSAGE)
    + make_tube(p_j, p_c1, R_PASSAGE)
    + make_ball(p_c1, R_PASSAGE)
    + make_tube(p_c1, p_c_out, R_PORT)
)

# Vertical M6 through-hole and counterbore
bolt_hole = Pos(BOLT_XY[0], BOLT_XY[1], -1.0) * Cylinder(
    radius=R_BOLT,
    height=Z_LEN + 2.0,
    align=(Align.CENTER, Align.CENTER, Align.MIN),
)
counterbore = Pos(BOLT_XY[0], BOLT_XY[1], Z_SEAT) * Cylinder(
    radius=R_CBORE,
    height=Z_LEN - Z_SEAT + 1.0,
    align=(Align.CENTER, Align.CENTER, Align.MIN),
)

result = (body - passages - bolt_hole - counterbore).solids()[0]
