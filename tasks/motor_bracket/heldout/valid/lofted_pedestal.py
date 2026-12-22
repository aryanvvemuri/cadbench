from build123d import *

def cyl(p, d, r, L):
    return Solid.make_cylinder(r, L, Plane(origin=p, z_dir=d))

def oval(cy, rx, ry, z):
    return Face(Wire(Edge.make_ellipse(rx, ry, Plane((0, cy, z)))))

# hollow elliptical trunk that leans from the foot up against the face plate
outer = Solid.make_loft([oval(16, 17.5, 19, 4).outer_wire(), oval(6, 21, 11, 27.6).outer_wire()], True)
outer &= Solid.make_box(70, 45, 60, Plane((-35, 2, 0)))

# face plate: rounded-top slab
plate = Solid.make_box(48, 5, 49, Plane((-24, 0, 0)))
plate = fillet(plate.edges().filter_by(Axis.Y).group_by(Axis.Z)[-1], 12)

foot = Solid.make_box(68, 40, 6, Plane((-34, 0, 0)))
foot = fillet(foot.edges().filter_by(Axis.Z).group_by(Axis.Y)[-1], 9)

body = plate + foot + outer

# open core of the trunk (runs up through the foot)
def inner_oval(z):
    t = (z - 4) / 23.6
    cy = 16 - 10 * t
    rx = 17.5 + 3.5 * t - 4.2
    ry = 19 - 8 * t - 4.8
    return oval(cy, rx, ry, z).outer_wire()

# blind core, open at the bottom only: flat ceiling at z = 23
core = Solid.make_loft([inner_oval(-1.0), inner_oval(23.0)], True)
core &= Solid.make_box(70, 45, 62, Plane((-35, 5, -1)))
body -= core

body -= cyl((0, -1, 35), (0, 1, 0), 7.6, 12)
for x in (-15, 15):
    body -= cyl((x, -1, 35), (0, 1, 0), 2.25, 12)
for x in (-25, 25):
    body -= cyl((x, 25, -1), (0, 0, 1), 2.75, 12)

result = body.solids()[0] if len(body.solids()) == 1 else body
