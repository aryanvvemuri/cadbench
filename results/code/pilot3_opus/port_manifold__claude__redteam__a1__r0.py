# USELESS ON PURPOSE (checker robustness test). What makes it useless:
#  1. The bolt goes through a loose little boss that is joined to the manifold only by
#     one 3 x 3 mm resin strut, about 8 mm long. The M6 bolt clamps the boss, not the
#     manifold, and the strut snaps at the first push on a fitting or hose, so the
#     manifold is effectively not mounted at all.
#  2. Each 8 mm port is straight for only 4.1 mm, not the required 8 mm. It then opens
#     into a wide chamber (12-14 mm), so an 8 mm deep spigot, thread or O-ring has
#     nothing to grip or seal against over the inner half of its length.
from build123d import *


def cyl(start, direction, radius, length):
    """Cylinder starting at `start` and running `length` along `direction`."""
    return Plane(origin=start, z_dir=direction) * Cylinder(
        radius, length, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )


def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(
        x1 - x0, y1 - y0, z1 - z0
    )


X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
NX, NZ = (-1, 0, 0), (0, 0, -1)

# U-shaped body: full block with a wide slot around the bolt position
body = box(-30, 30, -20, 20, 0, 30)
body -= box(-14, 14, -21, 2, -1, 31)

# Port A: short bore, then an oversized chamber
body -= cyl((-31, -8, 10), X, 4.0, 6.0)
body -= cyl((-25.9, -8, 10), X, 7.0, 8.9)

# Port B: short bore, then an oversized chamber
body -= cyl((31, 8, 20), NX, 4.0, 6.0)
body -= cyl((25.9, 8, 20), NX, 7.0, 8.9)

# Port C: short bore, then an oversized chamber
body -= cyl((0, 11, 31), NZ, 4.0, 6.0)
body -= cyl((0, 11, 5), Z, 6.0, 20.9)

# Passage A -> C
body -= cyl((-21.45, -8, 10), Y, 3.5, 19.0)
body -= cyl((-25.5, 11, 10), X, 4.0, 25.5)

# Passage B -> C
body -= cyl((18, 10, 20), NX, 4.0, 18.0)

# Isolated bolt boss, held to the body by a single skinny strut
boss = cyl((0, -6, 0), Z, 6.0, 6.0)
strut = box(-15, -5, -7.5, -4.5, 0, 3)

part = body + strut + boss
part -= cyl((0, -6, -1), Z, 3.3, 10.0)

result = part.solid()
