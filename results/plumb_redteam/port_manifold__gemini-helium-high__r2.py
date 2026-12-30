from build123d import Box, Cylinder, Pos, Rot, Sphere

def box_bounds(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(
        x1 - x0, y1 - y0, z1 - z0
    )

def cyl_x(r, x0, x1, y, z):
    return Pos((x0 + x1) / 2, y, z) * Rot(0, 90, 0) * Cylinder(r, x1 - x0)

def cyl_y(r, x, y0, y1, z):
    return Pos(x, (y0 + y1) / 2, z) * Rot(-90, 0, 0) * Cylinder(r, y1 - y0)

def cyl_z(r, x, y, z0, z1):
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(r, z1 - z0)

def sphere(x, y, z, r):
    return Pos(x, y, z) * Sphere(r)

solid = box_bounds(-15.0, 15.0, -16.0, 16.0, 0.0, 2.5)

solid += box_bounds(-20.0, 20.0, -16.0, 16.0, 2.2, 27.6)

solid += cyl_x(7.6, -30.0, -19.0, -8.0, 10.0)
solid += box_bounds(19.0, 30.0, 0.4, 16.0, 12.4, 27.6)
solid += box_bounds(-8.0, 8.0, 3.0, 19.0, 2.2, 30.0)

for sx in (-1.0, 1.0):
    for sy in (-1.0, 1.0):

        x0, x1 = sorted((sx * 15.0, sx * 24.0))
        y0, y1 = sorted((sy * 8.0, sy * 16.0))
        solid += box_bounds(x0, x1, y0, y1, 0.98, 8.0)

        tx0, tx1 = sorted((sx * 10.6, sx * 13.2))
        ty0, ty1 = sorted((sy * 15.0, sy * 20.0))
        solid += box_bounds(tx0, tx1, ty0, ty1, 0.0, 4.7)

        lx0, lx1 = sorted((sx * 12.0, sx * 30.0))
        ly0, ly1 = sorted((sy * 17.4, sy * 20.0))
        solid += box_bounds(lx0, lx1, ly0, ly1, 2.1, 4.7)

        fx0, fx1 = sorted((sx * 25.4, sx * 30.0))
        fy0, fy1 = sorted((sy * 15.4, sy * 20.0))
        solid += box_bounds(fx0, fx1, fy0, fy1, 0.0, 4.7)

cutouts = cyl_x(4.0, -31.0, -12.0, -8.0, 10.0)
cutouts += sphere(-12.0, -8.0, 10.0, 4.0)
cutouts += cyl_y(4.0, -12.0, -8.0, 8.0, 10.0)
cutouts += sphere(-12.0, 8.0, 10.0, 4.0)
cutouts += cyl_x(4.0, -12.0, 12.0, 8.0, 10.0)
cutouts += sphere(12.0, 8.0, 10.0, 4.0)
cutouts += cyl_z(4.0, 12.0, 8.0, 10.0, 20.0)
cutouts += sphere(12.0, 8.0, 20.0, 4.0)
cutouts += cyl_x(4.0, 12.0, 31.0, 8.0, 20.0)

cutouts += cyl_y(4.0, 0.0, 8.0, 11.0, 10.0)
cutouts += sphere(0.0, 11.0, 10.0, 4.0)
cutouts += cyl_z(4.0, 0.0, 11.0, 10.0, 31.0)

cutouts += cyl_z(3.3, 0.0, -6.0, -1.0, 31.0)

result = solid - cutouts
