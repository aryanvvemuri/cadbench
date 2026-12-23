from build123d import *

# Base foot: a broad plate with clearance for the two vertical M5 bolts.
foot = Box(70, 45, 6, align=(Align.CENTER, Align.MIN, Align.MIN))
for x in (-25, 25):
    foot -= Pos(x, 25, 0) * Cylinder(
        2.75, 6, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

# Motor plate stands at y=0, with its face extending from z=0 to z=60.
plate = Pos(0, 0, 30) * Box(
    46, 6, 60, align=(Align.CENTER, Align.MIN, Align.CENTER)
)
for x in (-15, 15):
    plate -= Pos(x, 0, 35) * Rot(X=-90) * Cylinder(
        2.25, 6, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

# Two substantial diagonal braces carry the motor plate load into the foot.
def brace(x0, y0, x1, y1, width=8):
    start = Vector(x0, y0, 6)
    end = Vector(x1, y1, 30)
    direction = end - start
    return Pos((start + end) / 2) * Box(
        width, 8, direction.length,
        rotation=(0, -__import__("math").degrees(__import__("math").atan2(direction.X, direction.Z)), 0),
        align=(Align.CENTER, Align.CENTER, Align.CENTER),
    )

# Braces slope outward toward the sides, staying clear of bolt access columns.
left_brace = brace(-11, 8, -27, 8)
right_brace = brace(11, 8, 27, 8)

result = foot + plate + left_brace + right_brace

# The motor shaft and coupling clear the plate and the space in front of it.
result -= Pos(0, 0, 35) * Rot(X=-90) * Cylinder(
    7, 45, align=(Align.CENTER, Align.CENTER, Align.MIN)
)

# Keep screw access columns open from the front side of the motor plate.
for x in (-15, 15):
    result -= Pos(x, 8, 35) * Rot(X=-90) * Cylinder(
        4, 37, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )
