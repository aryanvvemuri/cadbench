"""Valid port manifold 2: asymmetric stepped block with large L-shaped internal plenum chamber."""

from build123d import *


def pipe_segment(p1, p2, r):
    v = Vector(p2) - Vector(p1)
    with BuildPart() as seg:
        with Locations(Plane(origin=p1, z_dir=v)):
            Cylinder(r, v.length, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return seg.part


with BuildPart() as outer:
    # Outer block x in [-30, 30], y in [-20, 20], z in [0, 30]
    with Locations((0, 0, 15)):
        Box(60, 40, 30)

    # Asymmetric stepped external cutout on (+x, -y) corner (clear of all ports and bolt)
    with Locations((18.5, -13.0, 18.0)):
        Box(25, 16, 26, mode=Mode.SUBTRACT)

with BuildPart() as inner:
    # L-shaped internal plenum chamber (z = 5..25), >= 3.7 mm from bolt and >= 4.0 mm from outside
    with BuildSketch(Plane.XY.offset(5.0)):
        with Locations((-14.0, 0.0)):
            RectangleRounded(12.0, 28.0, 3.0)
        with Locations((-3.0, 11.5)):
            RectangleRounded(34.0, 9.0, 3.0)
    extrude(amount=20.0)

    # Port A: straight 8 mm bore from x = -30 into back plenum leg
    insert(pipe_segment((-31.0, -8.0, 10.0), (-15.0, -8.0, 10.0), 4.0))

    # Port B: straight 8 mm bore x = 30..20, then 9 mm angled bore into upper plenum leg
    insert(pipe_segment((31.0, 8.0, 20.0), (20.0, 8.0, 20.0), 4.0))
    with Locations((20.0, 8.0, 20.0)):
        Sphere(4.0)
    insert(pipe_segment((20.0, 8.0, 20.0), (11.0, 11.5, 18.0), 4.5))
    with Locations((11.0, 11.5, 18.0)):
        Sphere(4.5)

    # Port C: straight 8 mm bore from z = 30 down into upper plenum leg
    insert(pipe_segment((0.0, 11.0, 31.0), (0.0, 11.0, 18.0), 4.0))

    # M6 vertical mounting bolt hole (6.6 mm dia) at (0, 0)
    with Locations((0.0, 0.0, -2.0)):
        Cylinder(3.3, 34.0, align=(Align.CENTER, Align.CENTER, Align.MIN))

result = outer.part - inner.part
