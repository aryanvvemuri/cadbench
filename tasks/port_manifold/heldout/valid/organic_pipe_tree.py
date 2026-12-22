"""Valid port manifold 1: organic exposed-pipe tree manifold with swept 3D spline and ground base."""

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
C0 = (0.0, 11.0, 30.0)
C1 = (0.0, 11.0, 16.5)
J = (-13.0, 11.0, 16.5)

with BuildLine() as b_path_ln:
    Spline(B1, C1, J, tangents=[(-1, 0, 0), (-1, 0, 0), (-1, 0, 0)])
b_path = b_path_ln.wire()

with BuildPart() as outer:
    # Base foot connecting Port A, central M6 bolt tower, and Port B pier on z = 0..5
    with BuildSketch(Plane.XY):
        SlotCenterPoint((0, 0), (21, 8), height=13)
    extrude(amount=5.0)

    # Central M6 bolt tower z = 0..30 (R = 6.3 -> 3.0 mm wall around 6.6 mm hole)
    Cylinder(6.3, 30.0, align=(Align.CENTER, Align.CENTER, Align.MIN))

    # Port B support pier z = 0..20
    with Locations((21.0, 8.0, 0.0)):
        Cylinder(6.5, 20.0, align=(Align.CENTER, Align.CENTER, Align.MIN))

    # Outer pipe branches (R = 7.5 -> 15 mm flat sealing faces and 3.5 mm wall)
    insert(pipe_segment(A0, A1, 7.5))
    insert(pipe_segment(A1, J, 7.5))
    insert(pipe_segment(B0, B1, 7.5))
    insert(pipe_segment(C0, C1, 7.5))

    with BuildSketch(Plane(b_path ^ 0)):
        Circle(7.5)
    sweep(path=b_path)

    for pt in (A1, B1, C1, J):
        with Locations(pt):
            Sphere(7.5)

with BuildPart() as inner:
    # Inner fluid passages (R = 4.0 -> 8 mm dia everywhere, > 6 mm ball)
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

    # Vertical M6 bolt through-hole at (0, 0), 6.6 mm dia
    with Locations((0.0, 0.0, -2.0)):
        Cylinder(3.3, 34.0, align=(Align.CENTER, Align.CENTER, Align.MIN))

result = outer.part - inner.part
