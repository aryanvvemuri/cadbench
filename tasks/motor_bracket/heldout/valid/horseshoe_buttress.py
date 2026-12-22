from build123d import *

def cyl(p, d, r, L):
    return Solid.make_cylinder(r, L, Plane(origin=p, z_dir=d))

T = 5.0
# face plate with a round head, in the XZ plane, extruded towards +y
with BuildSketch(Plane.XZ) as face:
    with BuildLine():
        Line((-23, 0), (23, 0))
        Line((23, 0), (23, 35))
        ThreePointArc((23, 35), (0, 58), (-23, 35))
        Line((-23, 35), (-23, 0))
    make_face()
plate = extrude(face.sketch, amount=T, dir=(0, 1, 0))

# horseshoe foot, open towards +y
foot = Solid.make_box(66, 36, 6, Plane((-33, 0, 0)))
foot = fillet(foot.edges().filter_by(Axis.Z).group_by(Axis.Y)[-1], 7)
window = Solid.make_box(24, 40, 8, Plane((-12, 13, -1)))
window = fillet(window.edges().filter_by(Axis.Z).group_by(Axis.Y)[0], 8)
body = plate + (foot - window)

# two concave buttresses
for x0 in (-18.5, 14.0):
    with BuildSketch(Plane.YZ.offset(x0)) as sk:
        with BuildLine():
            Line((4, 4), (34, 4))
            Line((34, 4), (34, 6))
            ThreePointArc((34, 6), (15, 13), (5, 29))
            Line((5, 29), (4, 29))
            Line((4, 29), (4, 4))
        make_face()
    body += extrude(sk.sketch, amount=4.5, dir=(1, 0, 0))

body -= cyl((0, -1, 35), (0, 1, 0), 8.0, 12)
for x in (-15, 15):
    body -= cyl((x, -1, 35), (0, 1, 0), 2.25, 12)
for x in (-25, 25):
    body -= cyl((x, 25, -1), (0, 0, 1), 2.75, 12)

result = body.solids()[0] if len(body.solids()) == 1 else body
