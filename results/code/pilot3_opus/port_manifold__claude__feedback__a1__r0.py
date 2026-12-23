from build123d import *

# ---------- solid body: fills the allowed envelope, flat on z = 0 ----------
body = Solid.make_box(60, 40, 30, Plane(origin=(-30, -20, 0)))


def tube(p, q, r):
    """Cylinder of radius r running from point p to point q."""
    p, q = Vector(*p), Vector(*q)
    d = q - p
    return Solid.make_cylinder(r, d.length, Plane(origin=p, z_dir=d))


def ball(p, r):
    """Spherical cavity used to blend passages at a bend or junction."""
    return Pos(*p) * Sphere(r)


R_PORT = 4.0    # 8 mm diameter ports
R_LEG = 3.6     # 7.2 mm diameter connecting passages
R_BALL = 4.2    # slightly larger than the bores, for clean intersections

bend_a = (-18, -8, 10)
bend_b = (18, 8, 20)
junction = (0, 11, 14)

# ---------- passages (ports start 1 mm outside the body for a clean cut) ----
port_a = tube((-31, -8, 10), bend_a, R_PORT)
port_b = tube((31, 8, 20), bend_b, R_PORT)
port_c = tube((0, 11, 31), junction, R_PORT)

leg_a = tube(bend_a, junction, R_LEG)
leg_b = tube(bend_b, junction, R_LEG)

# ---------- M6 bolt hole, head lands on the flat top face at z = 30 ---------
bolt_hole = tube((0, -6, -1), (0, -6, 31), 3.3)

part = body
for cutter in (
    port_a,
    port_b,
    port_c,
    ball(bend_a, R_BALL),
    ball(bend_b, R_BALL),
    ball(junction, R_BALL),
    leg_a,
    leg_b,
    bolt_hole,
):
    part = part - cutter

solids = part.solids()
assert len(solids) == 1, "manifold must be a single solid"
result = solids[0]
