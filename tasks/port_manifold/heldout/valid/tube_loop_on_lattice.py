# Open tube frame: slim straight passages between ball joints close a loop
# A-C-B-A, carried on a flat lattice with four corner pads.
from build123d import *

def cyl(p, d, r, L):
    return Solid.make_cylinder(r, L, Plane(origin=p, z_dir=d))

def ball(r, c):
    return Solid.make_sphere(r).moved(Location(c))

def rod(p, q, r):
    a, b = Vector(*p), Vector(*q)
    return cyl(a, b - a, r, (b - a).length)

RI, RO = 3.15, 5.8      # passage and tube outer radius (wall 2.65)
JI, JO = 4.2, 6.9       # the same at the port joints

PA, PB, PC = (-18.5, -8, 10), (18.5, 8, 20), (0, 11, 18.2)
# waypoints: the branches leave every port joint at wide angles, so there are no
# knife-edge crotches between passages
Q, R, S = (-18, 0, 21), (-8, 6, 8), (19, 8, 9)
RUNS = [(PA, Q), (Q, PC), (PC, PB), (PA, R), (R, S), (S, PB)]

# flat lattice: four round pads tied to the bolt boss
frame = cyl((0, -6, 0), (0, 0, 1), 5.95, 6)
for sx in (-1, 1):
    for sy in (-1, 1):
        cx, cy = sx * 22, sy * 13
        frame += cyl((cx, cy, 0), (0, 0, 1), 4.5, 2.8)
        u = Vector(-cx, -6 - cy, 0).normalized()
        n = Vector(-u.Y, u.X, 0) * 2.25
        pts = [Vector(cx, cy, 0) + n, Vector(0, -6, 0) + n, Vector(0, -6, 0) - n, Vector(cx, cy, 0) - n]
        frame += Solid.extrude(Face(Wire.make_polygon(pts, close=True)), Vector(0, 0, 2.8))
    frame += Solid.make_box(4.5, 26, 2.8, Plane((sx * 22 - 2.25, -13, 0)))

outer = frame
void = None
for p, q in RUNS:
    outer += rod(p, q, RO)
    v = rod(p, q, RI)
    void = v if void is None else void + v
for c in (Q, R, S):
    outer += ball(RO, c)
    void += ball(RI, c)
for c in (PA, PB, PC):
    outer += ball(JO, c)
    void += ball(JI, c)
# port bosses and bores, each running to its joint centre
for p, d, n in (((-30, -8, 10), (1, 0, 0), 11.5),
                ((30, 8, 20), (-1, 0, 0), 11.5),
                ((0, 11, 30), (0, 0, -1), 11.8)):
    outer += cyl(p, d, 7.8, n)
    void += cyl(p, d, 4.0, n)
# posts from the lattice up into the tubes
outer += cyl((-21, -9, 0), (0, 0, 1), 3.5, 9)
outer += cyl((19, 8, 0), (0, 0, 1), 3.5, 8)
outer += cyl((0, 11, 0), (0, 0, 1), 3.0, 17)
outer += Solid.make_box(44, 4, 2.8, Plane((-22, 9, 0)))

part = outer - void
part -= cyl((0, -6, -1), (0, 0, 1), 3.3, 40)
part -= cyl((0, -6, 6), (0, 0, 1), 5.6, 30)
result = part.solids()[0] if len(part.solids()) == 1 else part
