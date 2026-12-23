from build123d import *


def box(x0, x1, y0, y1, z0, z1):
    """Axis-aligned box given by its limits."""
    return Solid.make_box(x1 - x0, y1 - y0, z1 - z0, Plane(origin=(x0, y0, z0)))


def tube(p, direction, length, r):
    """Cylinder of radius r starting at p and running along direction."""
    return Solid.make_cylinder(r, length, Plane(origin=p, z_dir=direction))


# ---------- solid body: flat on z = 0, flat top for bolt head and port C ----
body = box(-30, 30, -20, 20, 0, 30)

# ---------- ports: 8 mm bores, each ending inside a larger gallery ----------
port_a = tube((-31, -8, 10), (1, 0, 0), 16, 4.0)    # ends at x = -15
port_b = tube((31, 8, 20), (-1, 0, 0), 19, 4.0)     # ends at x = 12
port_c = tube((0, 11, 31), (0, 0, -1), 21, 4.0)     # ends at z = 10

# ---------- rectangular galleries, all at least 9 mm wide -------------------
# Sizes are staggered so that no cutter faces are coplanar or tangent.
gallery_a = box(-20, -11, -12.5, 16, 5, 15)         # from port A along +y
gallery_x = box(-15, 12, 6.5, 15.5, 5.5, 14.5)      # along x, below port C
gallery_b = box(8, 17, 3.5, 16, 5, 24.5)            # from port B downward

# ---------- M6 bolt hole, head lands on the flat top face at z = 30 ---------
bolt_hole = tube((0, -6, -1), (0, 0, 1), 32, 3.3)

part = body
for cutter in (
    gallery_a,
    gallery_x,
    gallery_b,
    port_a,
    port_b,
    port_c,
    bolt_hole,
):
    part = part - cutter

solids = part.solids()
assert len(solids) == 1, "manifold must be a single solid"
result = solids[0]
assert result.is_valid, "manifold must be a valid solid"
