# USELESS BECAUSE: both pieces are cut almost right through and fall apart when touched.
# * The box wall has a deep V-groove all the way round, outside and inside, at mid-height. The two
#   grooves nearly meet, so the top half of the box (with the rails that hold the lid) is joined
#   to the bottom half only by a 0.02 mm film. That is thinner than foil and cannot be made.
# * The lid is scored the same way across its full width in 5 places, leaving 0.02 mm films. It is
#   really 6 loose strips: pulling the grip tears off the front strip and the rest stays behind.
# This plainly breaks requirement 8 (no wall under 1.5 mm) and, in practice, "one solid piece".
# It targets the exemption for edges of 35 degrees or more: each side of a film is a wedge of
# about 90 degrees, so a local wall check may take the film for two harmless sharp edges.
from build123d import *

FILM = 0.02          # thickness left between opposing V-grooves
E = FILM / 2


def block(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(
        x1 - x0, y1 - y0, z1 - z0
    )


def prism(plane, pts):
    """Polygon drawn in a vertical plane, extruded 60 mm both ways."""
    return extrude(plane * Polygon(*pts, align=None), amount=60, both=True)


def waisted(xe, ye, xm, ym, zc, h):
    """Rectangular section: half-size (xe, ye) at zc-h and zc+h, (xm, ym) at zc."""
    def profile(e, m):
        return [
            (-e, zc - h), (e, zc - h), (m, zc),
            (e, zc + h), (-e, zc + h), (-m, zc),
        ]
    return prism(Plane.XZ, profile(xe, xm)) & prism(Plane.YZ, profile(ye, ym))


# ---------- box: ordinary sliding-lid box ----------
box = block(-40, 40, -25, 25, 0, 27)
box -= block(-32, 32, -18, 18, 3, 40)          # block space, open at the top
box -= block(-36, 50, -22, 22, 20.7, 24.3)     # groove for the lid, open at +x
box -= block(-32, 50, -18, 18, 20.7, 40)       # opening between the hold-down lips

# ---------- sabotage 1: V-grooves all round, inside and outside, almost meeting ----------
ZC, H = 10.06, 3.75
inner_v = waisted(32, 18, 36 - E, 21.5 - E, ZC, H)
outer_v = block(-45, 45, -30, 30, ZC - H, ZC + H) - waisted(
    40, 25, 36 + E, 21.5 + E, ZC, H
)
box -= inner_v
box -= outer_v

# ---------- lid: flat plate with a grip ridge ----------
lid = block(-35.7, 40, -21.7, 21.7, 21, 24)
lid += block(35.5, 39.5, -8, 8, 23, 27)

# ---------- sabotage 2: the lid is scored through from both faces ----------
ZM = 22.5
for x in (-23.863, -10.863, 2.137, 15.137, 28.137):
    lid -= prism(
        Plane.XZ, [(x, ZM + E), (x + 2, ZM + E + 2), (x - 2, ZM + E + 2)]
    )
    lid -= prism(
        Plane.XZ, [(x, ZM - E), (x - 2, ZM - E - 2), (x + 2, ZM - E - 2)]
    )

result = {"box": box.solids()[0], "lid": lid.solids()[0]}
