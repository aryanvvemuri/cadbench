# Thin-walled reservoir: one big chamber joins all three ports. The bolt goes
# down a solid chimney that is keyed into the -y wall.
from build123d import *

def cyl(p, d, r, L):
    return Solid.make_cylinder(r, L, Plane(origin=p, z_dir=d))

W = 2.65

shell = Solid.make_box(52, 36, 27, Plane((-26, -18, 0)))
shell = fillet(shell.edges().filter_by(Axis.Z), 6.0)

# port necks
shell += cyl((-30, -8, 10), (1, 0, 0), 8.0, 5)
shell += cyl((30, 8, 20), (-1, 0, 0), 8.0, 5)
shell += cyl((0, 11, 30), (0, 0, -1), 8.0, 4)

# chamber
cav = Solid.make_box(43.2, 36 - 2 * W, 21.35 - W, Plane((-21.6, -18 + W, W)))
cav = fillet(cav.edges().filter_by(Axis.Z), 5.0)
# round the floor edges only; the ceiling stays flat where the bores break in
cav = fillet(cav.faces().sort_by(Axis.Z)[0].edges(), 3.0)
rc = 3.3 + W
chimney = cyl((0, -6, -1), (0, 0, 1), rc, 30) + Solid.make_box(2 * rc, 14, 30, Plane((-rc, -20, -1)))
cav -= chimney
shell -= cav

# bores, 8 mm
shell -= cyl((-30, -8, 10), (1, 0, 0), 4.0, 10)
shell -= cyl((30, 8, 20), (-1, 0, 0), 4.0, 13)
shell -= cyl((0, 11, 30), (0, 0, -1), 4.0, 10)

# bolt
shell -= cyl((0, -6, -1), (0, 0, 1), 3.3, 40)
result = shell.solids()[0] if len(shell.solids()) == 1 else shell
