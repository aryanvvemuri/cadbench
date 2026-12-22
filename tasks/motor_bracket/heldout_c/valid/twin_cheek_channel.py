"""Sheet-style U: two 3.2 mm cheeks carry a slim motor bridge; cheeks are the only load path."""
from build123d import *

T = 3.2                      # cheek thickness
XI = 11.0                    # inner half width


def cuboid(x0, x1, y0, y1, z0, z1):
    return Pos(x0, y0, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=(Align.MIN,) * 3)


def cyl_y(x, z, r, y0, y1):
    return Solid.make_cylinder(r, y1 - y0, Plane(origin=(x, y0, z), x_dir=(1, 0, 0), z_dir=(0, 1, 0)))


foot = cuboid(-33, 33, 0, 34, 0, 4.4)
foot = chamfer(foot.edges().filter_by(Axis.Z), 2.0)
body = foot
for x0 in (-XI - T, XI):
    cheek = make_face(Polyline((x0, 0, 3.0), (x0, 30.0, 3.0), (x0, 30.0, 4.4),
                               (x0, 16.5, 28.0), (x0, 16.5, 29.0), (x0, 0, 29.0), close=True))
    body += extrude(cheek, amount=T, dir=(1, 0, 0))

# bridge: two screw ears and a cross web, 4.6 mm thick
body += cuboid(-XI - T, XI + T, 0, 4.6, 22.0, 30.0)
for s in (-1, 1):
    body += cyl_y(s * 15, 35, 6.4, 0, 4.6)
    body += cuboid(s * 15 - 6.4, s * 15 + 6.4, 0, 4.6, 28.0, 35.0)
    # short stiffener cylinder along the cheek top
    body += cyl_y(s * (XI + T / 2), 28.2, T / 2, 0, 14.0)

body -= cyl_y(0, 35, 7.5, -1, 46)
for s in (-1, 1):
    body -= cyl_y(s * 15, 35, 2.25, -1, 46)
    body -= cyl_y(s * 15, 35, 4.3, 4.6, 46)
    body -= Pos(s * 25, 25, -1) * Cylinder(2.75, 12, align=(Align.CENTER, Align.CENTER, Align.MIN))
    body -= Pos(s * 25, 25, 4.4) * Cylinder(5.7, 56, align=(Align.CENTER, Align.CENTER, Align.MIN))

result = body.solids()[0]
