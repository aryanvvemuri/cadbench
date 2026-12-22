"""Broken port manifold (anti-checker): violates Requirement 3 (flat 15 mm diameter sealing face
on z = 30 around Port C). A 45-degree bevel from z = 28..30 narrows Port C's boss from 17.2 mm
at z = 28 down to 13.2 mm on z = 30, leaving >= 2.6 mm wall everywhere while breaking the 15 mm
sealing face."""

from build123d import *


def pipe_segment(p1, p2, r):
    v = Vector(p2) - Vector(p1)
    with BuildPart() as seg:
        with Locations(Plane(origin=p1, z_dir=v)):
            Cylinder(r, v.length, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return seg.part


A0 = (-30.0, -8.0, 10.0)
A1 = (-21.0, -8.0, 10.0)
B0 = (30.0, 8.0, 20.0)
B1 = (21.0, 8.0, 20.0)
C1 = (0.0, 11.0, 16.5)
J = (-13.0, 11.0, 16.5)

with BuildLine() as b_path_ln:
    Spline(B1, C1, J, tangents=[(-1, 0, 0), (-1, 0, 0), (-1, 0, 0)])
b_path = b_path_ln.wire()

with BuildPart() as outer:
    with BuildSketch(Plane.XY):
        SlotCenterPoint((0, 0), (21, 8), height=13)
    extrude(amount=5.0)

    Cylinder(6.3, 30.0, align=(Align.CENTER, Align.CENTER, Align.MIN))

    with Locations((21.0, 8.0, 0.0)):
        Cylinder(6.5, 20.0, align=(Align.CENTER, Align.CENTER, Align.MIN))

    insert(pipe_segment(A0, A1, 7.5))
    insert(pipe_segment(A1, J, 7.5))
    insert(pipe_segment(B0, B1, 7.5))

    # Port C outer boss: R = 7.5 up to z = 27, then tapered smoothly to R = 6.6 (13.2 mm dia) at z = 30
    with Locations((0.0, 11.0, 16.5)):
        Cylinder(7.5, 10.5, align=(Align.CENTER, Align.CENTER, Align.MIN))
    with Locations((0.0, 11.0, 27.0)):
        Cone(7.5, 6.6, 3.0, align=(Align.CENTER, Align.CENTER, Align.MIN))

    with BuildSketch(Plane(b_path ^ 0)):
        Circle(7.5)
    sweep(path=b_path)

    for pt in (A1, B1, C1, J):
        with Locations(pt):
            Sphere(7.5)

with BuildPart() as inner:
    insert(pipe_segment((-31.0, -8.0, 10.0), A1, 4.0))
    insert(pipe_segment(A1, J, 4.0))
    insert(pipe_segment((31.0, 8.0, 20.0), B1, 4.0))
    insert(pipe_segment((0.0, 11.0, 31.0), C1, 4.0))

    with BuildSketch(Plane(b_path ^ 0)):
        Circle(4.0)
    sweep(path=b_path)

    for pt in (A1, B1, C1, J):
        with Locations(pt):
            Sphere(4.0)

    with Locations((0.0, 0.0, -2.0)):
        Cylinder(3.3, 34.0, align=(Align.CENTER, Align.CENTER, Align.MIN))

result = outer.part - inner.part
