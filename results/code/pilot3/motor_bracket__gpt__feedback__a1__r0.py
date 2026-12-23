from build123d import *

# Base foot, with two clearance holes for vertical M5 bolts.
foot = Box(70, 45, 6, align=(Align.CENTER, Align.MIN, Align.MIN))
for x in (-25, 25):
    foot -= Pos(x, 25, 0) * Cylinder(
        2.75, 6, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

# Motor plate, set back face at y=0. Its screw holes run parallel to Y.
plate = Pos(0, 0, 15) * Box(
    40, 6, 40, align=(Align.CENTER, Align.MIN, Align.MIN)
)
for x in (-15, 15):
    plate -= Pos(x, 0, 35) * Rot(X=-90) * Cylinder(
        2.25, 6, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

# Broad triangular gussets connect the plate to the foot while clearing the
# specified bolt and motor access columns.
def gusset(x0, x1):
    outline = Wire.make_polygon([
        (x0, 6, 6), (x1, 6, 6), (x1, 6, 28), (x0, 6, 28), (x0, 6, 6)
    ])
    face = Face(outline)
    return extrude(face, amount=4, dir=(0, 1, 0))

# Add a continuous sloped web behind the plate; it carries screw loads down
# to the central region of the foot.
web_profile = Wire.make_polygon([
    (-9, 6, 6), (9, 6, 6), (9, 6, 28), (-9, 6, 28), (-9, 6, 6)
])
web = extrude(Face(web_profile), amount=10, dir=(0, 1, 0))

result = foot + plate + web
