"""Round motor face on a tangent skirt, braced by two cylinders lying along the foot."""
from build123d import *


def cyl_y(x, z, r, y0, y1):
    return Solid.make_cylinder(r, y1 - y0, Plane(origin=(x, y0, z), x_dir=(1, 0, 0), z_dir=(0, 1, 0)))


def cuboid(x0, x1, y0, y1, z0, z1):
    return Pos(x0, y0, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=(Align.MIN,) * 3)


face = cyl_y(0, 35, 22.0, 0, 6.0)
skirt = cuboid(-22.0, 22.0, 0, 6.0, 2.0, 35.0)          # sides tangent to the disc
foot = cuboid(-34, 34, 0, 34, 0, 5.0)
foot = fillet(foot.edges().filter_by(Axis.Z).group_by(Axis.Y)[-1], 6.0)
body = foot + skirt + face
for s in (-1, 1):
    # inclined round brace, its side just sinking into the foot and the face
    a, b = Vector(s * 9.5, 22.0, 4.0), Vector(s * 9.5, 4.0, 22.0)
    body += Solid.make_cylinder(4.0, (b - a).length, Plane(origin=a, z_dir=(b - a).normalized()))
    body += Pos(*a) * Sphere(4.0)
    body += cyl_y(s * 18.0, 4.9, 3.6, 3.0, 17.0)         # rib bar resting on the foot
    body += Pos(s * 18.0, 17.0, 4.9) * Sphere(3.6)
body = body.clean()
seam = body.edges().filter_by(Axis.X).filter_by(
    lambda e: abs(e.center().Y - 6.0) < 1e-6 and abs(e.center().Z - 5.0) < 1e-6)
if seam:
    body = fillet(seam, 1.5)

body -= cyl_y(0, 35, 8.0, -1, 46)
for s in (-1, 1):
    body -= cyl_y(s * 15, 35, 2.25, -1, 46)
    body -= cyl_y(s * 15, 35, 4.6, 6.0, 46)
    body -= Pos(s * 25, 25, -1) * Cylinder(2.75, 12, align=(Align.CENTER, Align.CENTER, Align.MIN))
    body -= Pos(s * 25, 25, 5.0) * Cylinder(6.0, 56, align=(Align.CENTER, Align.CENTER, Align.MIN))

result = body.solids()[0]
