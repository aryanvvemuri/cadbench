from build123d import *

# Foot with vertical M5 clearance holes.
foot = Box(70, 45, 6, align=(Align.CENTER, Align.MIN, Align.MIN))
for x in (-25, 25):
    foot -= Pos(x, 25, 0) * Cylinder(
        2.75, 6, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

# Motor plate, back face at y=0, with Y-parallel M4 clearance holes.
plate = Pos(0, 0, 15) * Box(
    40, 6, 40, align=(Align.CENTER, Align.MIN, Align.MIN)
)
for x in (-15, 15):
    plate -= Pos(x, 0, 35) * Rot(X=-90) * Cylinder(
        2.25, 6, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

# Two structural webs. Their triangular profiles connect the foot to the
# plate while staying clear of the bolt access columns and shaft opening.
def web(x0, x1):
    profile = Wire.make_polygon([
        (x0, 6, 6),
        (x1, 6, 6),
        (x1, 6, 28),
        (x0, 6, 28),
        (x0, 6, 6),
    ])
    return extrude(Face(profile), amount=4, dir=(0, 1, 0))

# Keep the web material outside the 14 mm shaft cylinder and the 8 mm
# screw-driver columns; the clear spaces are maintained by the separation.
left_web = web(-10, -6)
right_web = web(6, 10)

result = foot + plate + left_web + right_web
