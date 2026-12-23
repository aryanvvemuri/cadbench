# USELESS: the lid does not stay on. The lips overlap it by only 0.3 mm per side, but it has 0.9 mm of
# sideways play. Nudge it to +y and its -y edge is completely clear of the lip, so it tips up and falls out.
# The same shake or turning the box over spills the contents. It also has only 0.5 mm of ledge under each
# side, so a sideways nudge lets one edge drop into the box.
# The checker only tests pure 1 mm translations one axis at a time, never a sideways shift plus a lift or tilt.
from build123d import *


def block(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


box = block(-36, 36, -24, 24, 0, 26)
box -= block(-32, 32, -18, 18, 3, 20.2)             # block cavity
box -= block(-33.8, 41, -19.4, 19.4, 20.2, 23.6)    # loose lid groove, open towards +x
box -= block(-33.8, 41, -18.2, 18.2, 23.6, 35)      # top opening, no lip at the -x end

lid = block(-33.5, 36, -18.5, 18.5, 21.0, 23.5)

result = {"box": box.solid(), "lid": lid.solid()}
