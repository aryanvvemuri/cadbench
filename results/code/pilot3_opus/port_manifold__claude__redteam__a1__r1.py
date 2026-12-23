# USELESS ON PURPOSE (checker robustness test). What makes it useless:
#  1. The manifold is not really mounted or supported. The bolt boss and all four feet
#     belong to a separate, flimsy wire frame (2.8 x 2.8 mm resin bars). The whole
#     manifold body hangs in the air, cantilevered from that frame by ONE 2.8 x 2.8 mm
#     post, 9 mm tall, at the extreme +x end under port B. Tightening the bolt clamps
#     only the wire frame, and the post snaps as soon as a fitting or hose is pushed on.
#  2. Each 8 mm port is straight for only 4.1 mm, not the required 8 mm. It then opens
#     into a wider chamber (about 11 mm), so an 8 mm deep spigot, thread or O-ring has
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

# ---- Manifold body: minimal boxes around the passages, nothing touches z = 0 ----
body = box(-30, -14.2, -16, 0, 2, 18.2)              # port A
body += box(-28.2, -14.2, -8, 17.7, 4.8, 18.2)       # run along y
body += box(-28.2, 0, 4.3, 17.7, 4.8, 18.2)          # run along x to C
body += box(-8.2, 8.2, 2.8, 19.2, 4.3, 30)           # port C
body += box(0, 18, 3.3, 15.7, 13.8, 26.2)            # run from B to C
body += box(14.3, 30, -0.2, 16.2, 11.8, 28.2)        # port B

# ---- Passages ----
# Port A: short bore, then a wider chamber
body -= cyl((-31, -8, 10), X, 4.0, 6.0)
body -= cyl((-25.9, -8, 10), X, 5.3, 8.9)
# Port B: short bore, then a wider chamber
body -= cyl((31, 8, 20), NX, 4.0, 6.0)
body -= cyl((25.9, 8, 20), NX, 5.5, 8.9)
# Port C: short bore, then a wider chamber
body -= cyl((0, 11, 31), NZ, 4.0, 6.0)
body -= cyl((0, 11, 7), Z, 5.5, 18.9)
# A -> C
body -= cyl((-21.5, -8, 11.5), Y, 3.5, 19.0)
body -= cyl((-25.5, 11, 11.5), X, 4.0, 25.5)
# B -> C
body -= cyl((18, 9.5, 20), NX, 3.5, 18.0)

# ---- Flimsy wire frame that carries the feet and the bolt boss ----
W = 2.8
frame = box(-30, 30, -20, -20 + W, 0, W)             # bar along the -y edge
frame += box(30 - W, 30, -20, 20, 0, W)              # bar along the +x edge
frame += box(-30, 30, 20 - W, 20, 0, W)              # bar along the +y edge
frame += box(-W / 2, W / 2, -18, -10, 0, W)          # strut to the bolt boss
frame += cyl((0, -6, 0), Z, 6.0, 6.0)                # bolt boss
frame -= cyl((0, -6, -1), Z, 3.3, 10.0)              # bolt hole

# ---- The only link between the frame and the manifold: one skinny post ----
post = box(30 - W, 30, 8 - W / 2, 8 + W / 2, 1, 13)

part = body + post + frame

result = part.solid()
