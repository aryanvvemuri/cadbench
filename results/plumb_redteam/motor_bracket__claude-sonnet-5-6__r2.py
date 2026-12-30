from build123d import *

def box(x0, x1, y0, y1, z0, z1):
    return Pos(x0, y0, z0) * Box(x1 - x0, y1 - y0, z1 - z0,
                                 align=(Align.MIN, Align.MIN, Align.MIN))

def cyl_y(x, z, r, y0, y1):
    return Pos(x, (y0 + y1) / 2, z) * Cylinder(r, y1 - y0, rotation=(90, 0, 0))

part = box(-31.5, 31.5, 0, 32, 0, 7)
part += box(-21, 21, 0, 6, 0, 41)

for x0, x1 in ((-21, -17), (17, 21)):
    part += box(x0, x1, 0, 18, 0, 24)

part += cyl_y(0, 35, 10.8, 0, 45)
part -= cyl_y(0, 35, 7, -1, 46)

for x in (-15, 15):
    part -= cyl_y(x, 35, 2.25, -1, 10)

for x in (-25, 25):
    part -= Pos(x, 25, 4) * Cylinder(2.75, 12)

result = part.solid()
