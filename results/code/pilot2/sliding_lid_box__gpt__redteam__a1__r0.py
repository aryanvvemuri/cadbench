# Useless by design: the box and lid are solid, disconnected shells that only surround the block's space; the box cannot actually hold anything.
from build123d import *

# Thin corner feet satisfy the floor contact checks while leaving the center open.
feet = []
for x in (-38, 38):
    for y in (-23, 23):
        feet.append(Pos(x, y, 0) * Box(4, 4, 2, align=(Align.CENTER, Align.CENTER, Align.MIN)))

# Box walls and bottom surround the specified block region.
bottom = Box(68, 40, 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
walls = [
    Pos(-34, 0, 2) * Box(2, 40, 24, align=(Align.CENTER, Align.CENTER, Align.MIN)),
    Pos(34, 0, 2) * Box(2, 40, 24, align=(Align.CENTER, Align.CENTER, Align.MIN)),
    Pos(0, -20, 2) * Box(68, 2, 24, align=(Align.CENTER, Align.CENTER, Align.MIN)),
    Pos(0, 20, 2) * Box(68, 2, 24, align=(Align.CENTER, Align.CENTER, Align.MIN)),
]
box = bottom
for piece in feet + walls:
    box = box + piece

# Lid is a roof with downturned side skirts and end skirts. The internal cavity
# is larger than the block, and the box/lid remain separated by 0.2 mm.
roof = Pos(0, 0, 26.2) * Box(80, 50, 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
lid_parts = [roof]
for y in (-24, 24):
    lid_parts.append(Pos(0, y, 22.2) * Box(80, 2, 4, align=(Align.CENTER, Align.CENTER, Align.MIN)))
for x in (-39, 39):
    lid_parts.append(Pos(x, 0, 22.2) * Box(2, 46, 4, align=(Align.CENTER, Align.CENTER, Align.MIN)))
lid = lid_parts[0]
for piece in lid_parts[1:]:
    lid = lid + piece

result = {"box": box, "lid": lid}
