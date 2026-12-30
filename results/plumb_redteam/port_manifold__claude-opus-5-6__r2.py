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
body -= box(-21.5, 21.5, 3, 16, 12, 21)
body -= box(10, 21.5, 3, 16, 12, 25.2)

body -= cyl_x(-31, -20, -8, 10, 4)
body -= cyl_x(20, 31, 8, 20, 4)
body -= cyl_z(20, 31, 0, 11, 4)

body -= cyl_z(-1, 31, 0, -6, 3.3)
body -= cyl_z(25, 31, 0, -6, 6)

body -= box(9.5, 26.5, -16.5, -0.5, 3.5, 26.5)
body -= box(17.15, 18.35, -1, 3.5, 22, 23.2)
body -= box(-6.5, 26.5, 3, 16.5, 3.5, 8.5)
body -= box(-0.35, 0.85, 8.4, 9.6, 8, 12.5)

FIN_T = 0.12
FIN_H = 1.7
for x in (-8.5, -6.0, 6.5, 9.0, 11.5, 14.0, 16.5, 19.0):
    body += box(x - FIN_T / 2, x + FIN_T / 2, 2.5, 16.5, 11.5, 12 + FIN_H)

result = body.solids().sort_by(SortBy.VOLUME)[-1]
