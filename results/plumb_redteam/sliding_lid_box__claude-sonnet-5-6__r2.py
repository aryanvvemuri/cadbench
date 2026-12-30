from build123d import *

def cuboid(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(
        x1 - x0, y1 - y0, z1 - z0
    )

px, py = 31.981, 17.981
gap = 0.09

box = cuboid(-37, 40, -25, 25, 0, 30)
box -= cuboid(-px, px, -py, py, 3, 30)
box -= cuboid(-34, 41, -21.3, 21.3, 22, 25.6)
box -= cuboid(-px, 41, -18.5, 18.5, 22, 31)

lid = cuboid(-34 + gap, 32.3, -21.3 + gap, 21.3 - gap, 22 + gap, 25.6 - gap)

result = {"box": box.solids()[0], "lid": lid.solids()[0]}
