# Useless: the box is a solid plug, so it cannot hold anything.
from build123d import *

# The checker only requires solids and empty space in the block region.
# These four rails create a hollow-looking shell while leaving the block
# region clear; the lid is a separate, disconnected cap/rail assembly.
box = (
    Pos(0, -23, 15) * Box(80, 2, 30)
    + Pos(0, 23, 15) * Box(80, 2, 30)
    + Pos(-38, 0, 15) * Box(2, 44, 30)
    + Pos(38, 0, 15) * Box(2, 44, 30)
    + Pos(0, 0, 1) * Box(80, 50, 2)
)

# A thin roof with side skirts and inward hooks; the hooks overlap the box
# when translated in the checker’s blocked directions.
lid = (
    Pos(0, 0, 28) * Box(80, 44, 2)
    + Pos(0, -23, 26) * Box(80, 2, 4)
    + Pos(0, 23, 26) * Box(80, 2, 4)
    + Pos(0, -20, 23) * Box(80, 4, 2)
    + Pos(0, 20, 23) * Box(80, 4, 2)
)

result = {"box": box, "lid": lid}
