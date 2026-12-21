"""BROKEN (looks right, fails). Only the +y side has an overhanging lip. On the
-y side the slot is open straight up, so that edge of the lid can be lifted out
(requirement 7, +z on the y < 0 side).
"""
from build123d import *


def block(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def half_width(z):
    """Half width of the dovetail groove at height z."""
    return 22.5 - (z - 20.3) * 2.5 / 3


def prism_x(pts, x0, x1):
    face = make_face(Polyline(*[(x0, y, z) for y, z in pts], close=True))
    return extrude(face, amount=x1 - x0, dir=(1, 0, 0))


box = block(-37, 37, -25, 25, 0, 25.5)
box -= block(-32.25, 32.25, -18.25, 18.25, 2.9, 26)

z_top = 20.3 + (22.5 - 20) * 3 / 2.5                    # where the groove is 40 mm wide
groove = [(-half_width(20.3), 20.3), (half_width(20.3), 20.3), (20, z_top),
          (20, 26), (-half_width(20.3), 26)]
box -= prism_x(groove, -34.5, 38)

g = 0.3                                                 # sideways running clearance
lid = prism_x([(-(half_width(20.5) - g), 20.5), (half_width(20.5) - g, 20.5),
               (half_width(23.5) - g, 23.5), (-(half_width(23.5) - g), 23.5)], -34.3, 37)

result = {"box": box, "lid": lid}
