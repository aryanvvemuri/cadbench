from build123d import *

def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(
        x1 - x0, y1 - y0, z1 - z0
    )

def cyl_y(x, z, r, y0, y1):
    return Pos(x, (y0 + y1) / 2, z) * Rot(90, 0, 0) * Cylinder(r, y1 - y0)

foot = box(-33, 33, 0, 35, 0, 7)
wall = box(-21, 21, 0, 8, 0, 26)
gusset_profile = Plane.YZ * Polygon(
    (4, 3), (33, 3), (33, 7), (8, 26), (4, 26), align=None
)
gusset = extrude(gusset_profile, amount=5, both=True)

plate = box(-21, 21, 0, 5, 29, 49)

neck_left = box(-17, -13, 0, 5, 25, 30)
neck_right = box(13, 17, 0, 5, 25, 30)

body = foot + wall + gusset + plate + neck_left + neck_right

body -= cyl_y(0, 35, 7.5, -1, 46)
body -= box(-7.5, 7.5, -1, 46, 27.5, 35)

for sx in (-1, 1):

    body -= Pos(sx * 25, 25, 5) * Cylinder(2.75, 20)

    body -= cyl_y(sx * 15, 35, 2.25, -1, 10)

result = body.solid()
