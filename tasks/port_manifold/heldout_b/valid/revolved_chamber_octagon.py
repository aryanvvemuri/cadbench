"""Central revolved mixing chamber under port C, fed by two inclined drillings."""
from build123d import *

CX, CY = 0.0, 11.0


def bore(a, b, r):
    a, b = Vector(*a), Vector(*b)
    d = b - a
    return Solid.make_cylinder(r, d.length, Plane(origin=a, z_dir=d.normalized()))


# body: octagonal plan with bevelled top edges
oct_pts = [(-30, -16), (-26, -20), (26, -20), (30, -16), (30, 16), (26, 20), (-26, 20), (-30, 16)]
body = extrude(make_face(Polyline(*[(x, y, 0) for x, y in oct_pts], close=True)), amount=30, dir=(0, 0, 1))
body = chamfer(body.faces().sort_by(Axis.Z)[-1].edges(), 1.0)

# chamber: profile in the XZ half plane, revolved about the port C axis
with BuildSketch(Plane.XZ) as prof:
    with BuildLine():
        Line((0, 7.0), (3.5, 7.0))
        ThreePointArc((3.5, 7.0), (5.4, 7.9), (6.25, 10.0))
        Line((6.25, 10.0), (6.25, 15.0))
        Line((6.25, 15.0), (4.0, 20.0))
        Line((4.0, 20.0), (4.0, 30.0))
        Line((4.0, 30.0), (0, 30.0))
        Line((0, 30.0), (0, 7.0))
    make_face()
chamber = revolve(prof.sketch, axis=Axis.Z)
chamber = Pos(CX, CY, 0) * chamber

fluid = chamber
# port A
fluid += bore((-30, -8, 10), (-17, -8, 10), 4.0)
fluid += Pos(-17, -8, 10) * Sphere(4.0)
fluid += bore((-17, -8, 10), (-11, 5, 11), 3.6)
fluid += Pos(-11, 5, 11) * Sphere(3.6)
fluid += bore((-11, 5, 11), (CX, CY, 12), 3.6)
# port B
fluid += bore((30, 8, 20), (17, 8, 20), 4.0)
fluid += Pos(17, 8, 20) * Sphere(4.0)
fluid += bore((17, 8, 20), (CX, CY, 13), 3.6)
body -= fluid

# bolt: counterbored seat at z = 6, ringed below by a shallow relief groove
body -= Pos(0, -6, 15) * Cylinder(3.3, 40)
body -= Pos(0, -6, 6) * Cylinder(6.0, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))
# side pockets in the -y face
for x in (-13.5, 13.5):
    body -= Pos(x, -20, 17) * Rot(90, 0, 0) * Cylinder(5.0, 12)

result = body.solids()[0]
