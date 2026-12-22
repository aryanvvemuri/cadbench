"""Plain prismatic box: flat lid riding on ledges under two overhanging lips."""
from build123d import *


def cuboid(x0, x1, y0, y1, z0, z1):
    return Pos(x0, y0, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=(Align.MIN,) * 3)


box = cuboid(-36, 36, -23.6, 23.6, 0, 26.2)
box -= cuboid(-32.25, 32.25, -18.25, 18.25, 3, 40)          # block pocket
box -= cuboid(-33.0, 40, -21.6, 21.6, 21.0, 24.2)           # lid groove, open at +x
box -= cuboid(-33.0, 40, -19.4, 19.4, 21.0, 40)             # window between lips
box -= cuboid(32.0, 40, -21.6, 21.6, 21.0, 40)              # +x end: lips stop at x = 32

lid = cuboid(-32.8, 36, -21.4, 21.4, 21.2, 24.0)
# raised thumb pad at the free end, outside the lips
lid += cuboid(32.4, 36, -15, 15, 23.9, 27.0)

result = {"box": box.solids()[0], "lid": lid.solids()[0]}
