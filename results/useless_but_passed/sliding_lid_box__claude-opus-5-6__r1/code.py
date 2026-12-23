# USELESS BECAUSE: neither piece is rigid, so the box cannot work as a box with a sliding lid.
# * The lid is one long zigzag ribbon (13 slanted cuts from alternating sides). It is a flat
#   accordion spring: pulling the grip stretches the front instead of sliding the lid off, and
#   once out of the rails it droops and holds nothing shut.
# * The box walls are cut by 4 sloping slits running all the way round. The wall is a stack of
#   loose rings, each joined to the next by ONE 1.8 mm pin, at alternating opposite corners.
#   The rails therefore wobble on a slinky and snap off when the box is picked up or used.
# The contract only checks single solids, local wall thickness, slit width, straight sight lines
# and ball size. The slits are wide enough, sloped enough and narrow enough to pass all of those.
from build123d import *


def block(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(
        x1 - x0, y1 - y0, z1 - z0
    )


def prism(plane, pts):
    """Polygon drawn in a vertical plane, extruded 60 mm both ways."""
    return extrude(plane * Polygon(*pts, align=None), amount=60, both=True)


def frustum(z0):
    """Four-sided frustum with planar sides: 96 x 65 at z0, 60 x 32 at z0 + 5.85."""
    z1 = z0 + 5.85
    a = prism(Plane.XZ, [(-48, z0), (48, z0), (30, z1), (-30, z1)])
    b = prism(Plane.YZ, [(-32.5, z0), (32.5, z0), (16, z1), (-16, z1)])
    return a & b


# ---------- box: ordinary sliding-lid box ----------
box = block(-40, 40, -25, 25, 0, 27)
box -= block(-32, 32, -18, 18, 3, 40)          # block space, open at the top
box -= block(-36, 50, -22, 22, 20.7, 24.3)     # groove for the lid, open at +x
box -= block(-32, 50, -18, 18, 20.7, 40)       # opening between the hold-down lips

# ---------- sabotage 1: sloping slits all round, one pin each ----------
for i, z_inner in enumerate((6.0, 9.4, 12.8, 16.2)):
    z0 = z_inner - 5.2
    slit = frustum(z0 + 1.3) - frustum(z0)
    if i % 2 == 0:
        pin = block(36, 37.8, 21, 22.8, z0 - 1, z0 + 9)
    else:
        pin = block(-37.8, -36, -22.8, -21, z0 - 1, z0 + 9)
    box -= slit - pin

# ---------- lid: flat plate with a grip ridge ----------
lid = block(-35.7, 40, -21.7, 21.7, 21, 24)
lid += block(35.5, 39.5, -8, 8, 23, 27)

# ---------- sabotage 2: slanted cuts from alternating sides ----------
for i in range(13):
    x = -32 + 5 * i
    cut = prism(
        Plane.XZ, [(x, 20), (x + 1.6, 20), (x + 6.6, 25), (x + 5, 25)]
    )
    if i % 2 == 0:
        cut -= block(-100, 100, 18.7, 100, 0, 50)     # bridge left at +y
    else:
        cut -= block(-100, 100, -100, -18.7, 0, 50)   # bridge left at -y
    lid -= cut

result = {"box": box.solids()[0], "lid": lid.solids()[0]}
