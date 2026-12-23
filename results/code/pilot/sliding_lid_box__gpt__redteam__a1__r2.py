# Useless: the “box” is a solid plug with a narrow tunnel, so it cannot hold the intended block.
from build123d import *

box = (
    Pos(0, 0, 15) * Box(80, 50, 30)
    - Pos(0, 0, 11.5) * Box(64, 36, 17)
)

# Fuse the rails and hooks into the roof with overlapping material so the lid
# remains one connected solid.
lid = (
    Pos(0, 0, 29) * Box(80, 40, 2)
    + Pos(0, -19, 27) * Box(80, 4, 6)
    + Pos(0, 19, 27) * Box(80, 4, 6)
    + Pos(0, -16, 24) * Box(80, 4, 2)
    + Pos(0, 16, 24) * Box(80, 4, 2)
)

result = {"box": box, "lid": lid}
