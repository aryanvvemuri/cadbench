# Three bent pipes meeting in a spherical hub, on a flat base plate with a
# separate bolt boss.
from build123d import *

def cyl(p, d, r, L):
    return Solid.make_cylinder(r, L, Plane(origin=p, z_dir=d))

def pipe(pts, t0, t1, r):
    path = Edge.make_spline([Vector(*p) for p in pts], [Vector(*t0), Vector(*t1)])
    prof = Wire(Edge.make_circle(r, Plane(origin=path @ 0, z_dir=path % 0)))
    return Solid.sweep(Face(prof), path, is_frenet=False)

RI, RO = 3.3, 6.0          # passage radius, pipe outer radius (wall 2.7)
RS = 6.8                    # outer radius round the ball joint at each bore end
HUB = (0, 8, 14)
BR = 4.0                   # port bore radius

paths = [
    # (start just inside the port, waypoint, hub), start tangent, end tangent
    ([(-21.5, -8, 10), (-11, -1, 11), HUB], (1, 0, 0), (1, 0.6, 0.3)),
    ([(21.5, 8, 20), (11, 8.5, 18.5), HUB], (-1, 0, 0), (-1, 0, -0.4)),
]

outer = Solid.make_sphere(8.2).moved(Location(HUB))
void = Solid.make_sphere(5.4).moved(Location(HUB))
for pts, t0, t1 in paths:
    start = pts[0]
    outer += pipe(pts, t0, t1, RO)
    outer += Solid.make_sphere(RS).moved(Location(start))
    void += pipe(pts, t0, t1, RI)
    void += Solid.make_sphere(BR).moved(Location(start))

# the top port drops straight into the hub
c0, c1 = Vector(0, 11, 21.5), Vector(*HUB)
u = c1 - c0
outer += cyl(c0, u, RO, u.length) + Solid.make_sphere(RS).moved(Location(c0))
void += cyl(c0, u, RI, u.length) + Solid.make_sphere(BR).moved(Location(c0))

# open up the crotch between the top and the +x branch (no thin septum there)
for c, r in (((3.2, 9.2, 18.6), 3.4), ((2.4, 9.0, 16.8), 3.6)):
    outer += Solid.make_sphere(r + 2.8).moved(Location(c))
    void += Solid.make_sphere(r).moved(Location(c))

# port bosses (sealing flanges) and bores
for face, d in (((-30, -8, 10), (1, 0, 0)), ((30, 8, 20), (-1, 0, 0)), ((0, 11, 30), (0, 0, -1))):
    outer += cyl(face, d, 7.8, 8.6)
    void += cyl(face, d, BR, 8.6)

# base plate, hub pedestal, props under the two end flanges, bolt boss
base = Solid.make_box(56, 36, 3, Plane((-28, -18, 0)))
base = fillet(base.edges().filter_by(Axis.Z), 5)
outer += base
outer += Solid.make_cone(9, 6.5, 11, Plane((0, 8, 0)))
outer += Solid.make_box(6, 8, 6, Plane((-28, -12, 1.5)))
outer += Solid.make_box(6, 8, 12, Plane((22, 4, 1.5)))
outer += cyl((0, -6, 0), (0, 0, 1), 6.4, 7)

part = outer - void
part -= cyl((0, -6, -1), (0, 0, 1), 3.3, 40)
part -= cyl((0, -6, 7), (0, 0, 1), 5.6, 30)
result = part.solids()[0] if len(part.solids()) == 1 else part
