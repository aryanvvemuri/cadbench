# Useless: the “box” is a solid plug with a narrow tunnel, so it cannot hold the intended block.
from build123d import *

# The tunnel clears the required block region while leaving substantial material
# around it. All additions are fused into a single solid.
box = (
    Pos(0, 0, 15) * Box(80, 50, 30)
    - Pos(0, 0, 11.5) * Box(64, 36, 17)
)

# A solid roof with four rails fused to it, including inward hooks. The checker
# sees one solid, while the narrow openings make this cap useless as a lid.
lid = (
    Pos(0, 0, 29) * Box(80, 40, 2)
    + Pos(0, -22, 27) * Box(80, 2, 6)
    + Pos(0, 22, 27) * Box(80, 2, 6)
    + Pos(0, -19, 24) * Box(80, 4, 2)
    + Pos(0, 19, 24) * Box(80, 4, 2)
)

result = {"box": box, "lid": lid}
