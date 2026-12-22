# Bow-ended box with a barrel-vaulted lid. Round beads along the lid run in
# round grooves in the side walls.
from build123d import *

GAP = 0.15
XL, XR = -40.0, 40.0

def block(x0, x1, y0, y1, z0, z1):
    return Solid.make_box(x1 - x0, y1 - y0, z1 - z0, Plane((x0, y0, z0)))

def plan(left_end, left_mid, right_end, right_mid, hw, z0, z1):
    """plan shape with two bowed ends, extruded from z0 to z1"""
    e = [
        Edge.make_three_point_arc((right_end, -hw, z0), (right_mid, 0, z0), (right_end, hw, z0)),
        Edge.make_line((right_end, hw, z0), (left_end, hw, z0)),
        Edge.make_three_point_arc((left_end, hw, z0), (left_mid, 0, z0), (left_end, -hw, z0)),
        Edge.make_line((left_end, -hw, z0), (right_end, -hw, z0)),
    ]
    return Solid.extrude(Face(Wire(e)), Vector(0, 0, z1 - z0))

def rod(y, z, r, x0, x1):
    return Solid.make_cylinder(r, x1 - x0, Plane(origin=(x0, y, z), x_dir=(0, 1, 0), z_dir=(1, 0, 0)))

HW = 24.65
# ---- box ----
outer = plan(-35.8, -37.6, 33.9, 35.5, HW, 0, 28.0)
# side walls stop at z = 27, only the closed -x end is higher
outer -= block(-34.0, XR, -HW - 1, HW + 1, 27.0, 40)
cav = plan(-32.3, -33.6, 32.2, 33.8, HW, 3.0, 40) & block(XL, XR, -18.2, 18.2, 3.0, 40)
box = outer - cav
# lid channel above the ledge
box -= block(-34.0, XR, -21.0, 21.0, 21.0, 40)
for s in (-1, 1):
    box -= rod(s * 21.2, 23.5, 1.75, -34.0, XR)
# hollow under the floor, leaving a rim to stand on
box -= block(-29, 29, -16.5, 16.5, -1, 1.35)

# ---- lid ----
R = (21.2 ** 2 + 2.7 ** 2) / (2 * 2.7)
zc = 26.2 - R
t = 1.7
disc = lambda r: rod(0, zc, r, XL, XR)
foot_of_stop = -34.0 + GAP
footprint = plan(foot_of_stop, foot_of_stop - 0.001, 33.9, 35.5, HW, 0, 40)
vault = (disc(R + t / 2) - disc(R - t / 2)) & block(XL, XR, -21.2, 21.2, 21.0, 40)
lid = vault
for s in (-1, 1):
    lid += rod(s * 21.2, 23.5, 1.6, XL, XR)
lid &= footprint
# end cap closing the vault over the +x wall
# same curvature for both faces, so the wall keeps its thickness
band = plan(20, 19.99, 33.9, 35.5, HW, 0, 40) - plan(10, 9.99, 32.2, 33.8, HW, -1, 41)
cap = disc(R) & block(XL, XR, -21.0 + GAP, 21.0 - GAP, 21.0 + GAP, 40) & band
lid += cap

result = {"box": box, "lid": lid}
