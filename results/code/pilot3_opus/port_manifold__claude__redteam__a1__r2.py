# USELESS ON PURPOSE (checker robustness test). What makes it useless:
#  1. The manifold is not held by its mounting. The M6 bolt and the four feet belong to a
#     separate thin frame, and the only link from that frame to the manifold body is a
#     folded resin wire, 2.8 x 2.8 mm thick and nearly half a metre long (5 stacked zigzag
#     layers). It is a very soft spring, attached at one far corner of the body. The body
#     droops and tilts under its own weight, so the ports do not stay at their positions.
#     Tightening the bolt clamps only the frame, and pushing on any fitting or hose swings
#     the body around or snaps the wire.
#  2. Each 8 mm port is straight for only about 4 mm, not the required 8 mm. It then opens
#     into a wider chamber, so an 8 mm deep spigot or thread has nothing to grip or seal
#     against over the inner half of its length.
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

# ---- Thin frame that carries the feet and the bolt boss ----
W = 2.8
frame = box(-30, 30, -20, -20 + W, 0, W)             # bar along the -y edge
frame += box(30 - W, 30, -20, 20, 0, W)              # bar along the +x edge
frame += box(-30, 30, 20 - W, 20, 0, W)              # bar along the +y edge
frame += box(-W / 2, W / 2, -18, -10, 0, W)          # strut to the bolt boss
frame += cyl((0, -6, 0), Z, 6.0, 6.0)                # bolt boss
frame -= cyl((0, -6, -1), Z, 3.3, 10.0)              # bolt hole

# ---- The only link between frame and manifold: a long, soft, folded wire ----
YA, YB = -20.0, -2.5                                 # y extent of the zigzag
XS = [8.0 + 4.8 * i for i in range(5)]               # left edges of the 5 strands
ZS = [5.0, 10.0, 15.0, 20.0, 25.0]                   # undersides of the 5 layers

spring = None
for z in ZS:
    for x in XS:                                     # strands along y
        strand = box(x, x + W, YA, YB, z, z + W)
        spring = strand if spring is None else spring + strand
    for i in range(4):                               # U-turns, alternating ends
        if i % 2 == 0:
            spring += box(XS[i], XS[i + 1] + W, YB - W, YB, z, z + W)
        else:
            spring += box(XS[i], XS[i + 1] + W, YA, YA + W, z, z + W)

# Risers join the layers end to end, at alternating corners.
# Corner Q: first strand, -y end.  Corner P: last strand, +y end.
def riser_q(z0, z1):
    return box(XS[0], XS[0] + W, YA, YA + W, z0, z1)


def riser_p(z0, z1):
    return box(XS[4], XS[4] + W, YB - W, YB, z0, z1)


# With 5 strands and 4 U-turns, each layer runs from corner Q to corner P.
spring += riser_q(0, ZS[0] + W)                      # frame -> layer 1
spring += riser_p(ZS[0], ZS[1] + W)                  # layer 1 -> 2
spring += riser_q(ZS[1], ZS[2] + W)                  # layer 2 -> 3
spring += riser_p(ZS[2], ZS[3] + W)                  # layer 3 -> 4
spring += riser_q(ZS[3], ZS[4] + W)                  # layer 4 -> 5
spring += box(XS[4], XS[4] + W, YB - W, 1.0, ZS[4], ZS[4] + W)  # layer 5 -> body

part = body + spring + frame

result = part.solid()
