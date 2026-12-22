# Sculpted solid block: waisted plan, sloping "ski jump" top at the A end, one
# S-shaped swept passage from A to B and a riser to C. The bolt sits in a deep
# counterbore.
from build123d import *

def cyl(p, d, r, L):
    return Solid.make_cylinder(r, L, Plane(origin=p, z_dir=d))

# plan outline: straight ends for the ports, hollowed -y flank
with BuildSketch(Plane.XY) as pl:
    with BuildLine():
        Line((30, -19), (30, 19))
        Line((30, 19), (-30, 19))
        Line((-30, 19), (-30, -19))
        ThreePointArc((-30, -19), (0, -15), (30, -19))
    make_face()
body = extrude(pl.sketch, amount=30)

# side profile
with BuildSketch(Plane.XZ) as sd:
    with BuildLine():
        Line((-30, 0), (30, 0))
        Line((30, 0), (30, 29))
        ThreePointArc((30, 29), (21, 29.7), (12, 30))
        Line((12, 30), (-10, 30))
        ThreePointArc((-10, 30), (-19, 22), (-30, 19))
        Line((-30, 19), (-30, 0))
    make_face()
body &= extrude(sd.sketch, amount=25, both=True)

RI = 3.6
pts = [(-21.5, -8, 10), (-12, -3, 11), (0, 8, 14.5), (11, 9, 18.5), (21.5, 8, 20)]
path = Edge.make_spline([Vector(*p) for p in pts], [Vector(1, 0, 0), Vector(1, 0, 0)])
prof = Face(Wire(Edge.make_circle(RI, Plane(origin=path @ 0, z_dir=path % 0))))
void = Solid.sweep(prof, path)
for c in (pts[0], pts[-1]):
    void += Solid.make_sphere(4.0).moved(Location(c))
# riser from the S-bend up to port C
a, b = Vector(0, 8, 14.5), Vector(0, 11, 22)
void += cyl(a, b - a, RI, (b - a).length)
void += Solid.make_sphere(4.4).moved(Location(a))
void += Solid.make_sphere(4.0).moved(Location(b))
# small gallery in the crotch behind the riser, so no thin blade of material is
# left between the two passages
for c, r in (((2.8, 9.4, 17.6), 3.8), ((2.0, 9.0, 16.0), 4.0)):
    void += Solid.make_sphere(r).moved(Location(c))
for p, d in (((-30, -8, 10), (1, 0, 0)), ((30, 8, 20), (-1, 0, 0)), ((0, 11, 30), (0, 0, -1))):
    void += cyl(p, d, 4.0, 9.4)
body -= void

body -= cyl((0, -6, -1), (0, 0, 1), 3.3, 40)
body -= cyl((0, -6, 22), (0, 0, 1), 5.8, 20)
result = body.solids()[0] if len(body.solids()) == 1 else body
