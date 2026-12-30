from build123d import *

def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(
        x1 - x0, y1 - y0, z1 - z0
    )

def cyl_x(x0, x1, y, z, r):
    return Pos((x0 + x1) / 2, y, z) * Rot(0, 90, 0) * Cylinder(r, x1 - x0)

def cyl_z(z0, z1, x, y, r):
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(r, z1 - z0)

body = box(-30, 30, -20, 20, 0, 30)

body -= box(-21.5, -10, -13, 16, 5, 21)
body -= box(-21.5, 21.5, 3, 16, 9, 21)
body -= box(10, 21.5, 3, 16, 9, 25.2)

body -= cyl_x(-31, -20, -8, 10, 4)
body -= cyl_x(20, 31, 8, 20, 4)
body -= cyl_z(20, 31, 0, 11, 4)

body -= cyl_z(-1, 31, 0, -6, 3.3)
body -= cyl_z(25, 31, 0, -6, 6)

FIN_T = 0.12
FIN_H = 1.7
for i in range(12):
    x = -8.5 + 2.5 * i
    x0, x1 = x - FIN_T / 2, x + FIN_T / 2
    floor_fin = box(x0, x1, 2.5, 16.5, 8.5, 9 + FIN_H)
    wall_fin = box(x0, x1, 16 - FIN_H, 16.5, 8.5, 21)
    body += floor_fin + wall_fin

result = body.solids().sort_by(SortBy.VOLUME)[-1]
