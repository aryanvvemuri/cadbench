import math
from build123d import *

port_r = 4.0
bend_r = 6.0
s2 = math.sqrt(2.0)

with BuildLine() as ac_line:
    Line((-31.0, -8.0, 10.0), (-21.0, -8.0, 10.0))
    ThreePointArc(
        (-21.0, -8.0, 10.0),
        (-21.0 + bend_r / s2, -2.0 - bend_r / s2, 10.0),
        (-15.0, -2.0, 10.0),
    )
    Line((-15.0, -2.0, 10.0), (-15.0, 5.0, 10.0))
    ThreePointArc(
        (-15.0, 5.0, 10.0),
        (-9.0 - bend_r / s2, 5.0 + bend_r / s2, 10.0),
        (-9.0, 11.0, 10.0),
    )
    Line((-9.0, 11.0, 10.0), (-6.0, 11.0, 10.0))
    ThreePointArc(
        (-6.0, 11.0, 10.0),
        (-6.0 + bend_r / s2, 11.0, 16.0 - bend_r / s2),
        (0.0, 11.0, 16.0),
    )
    Line((0.0, 11.0, 16.0), (0.0, 11.0, 31.0))

with BuildPart() as ac_part:
    with BuildSketch(
        Plane(origin=(-31.0, -8.0, 10.0), x_dir=(0.0, 1.0, 0.0), z_dir=(1.0, 0.0, 0.0))
    ):
        Circle(port_r)
    sweep(path=ac_line.wire())

u = 21.0
dy = 3.0
dz = -3.0
v = math.hypot(dy, dz)
arc_r = (u * u + v * v) / (2.0 * v)
phi = 0.5 * math.asin(u / arc_r)
u_mid = arc_r * math.sin(phi)
v_mid = arc_r * (1.0 - math.cos(phi))
q_mid = (21.0 - u_mid, 8.0 + dy * (v_mid / v), 20.0 + dz * (v_mid / v))

with BuildLine() as b_line:
    Line((31.0, 8.0, 20.0), (21.0, 8.0, 20.0))
    ThreePointArc((21.0, 8.0, 20.0), q_mid, (0.0, 11.0, 17.0))

with BuildPart() as b_part:
    with BuildSketch(
        Plane(origin=(31.0, 8.0, 20.0), x_dir=(0.0, -1.0, 0.0), z_dir=(-1.0, 0.0, 0.0))
    ):
        Circle(port_r)
    sweep(path=b_line.wire())

with BuildPart() as manifold:
    Box(60.0, 40.0, 30.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    with Locations((0.0, 11.0, 17.0)):
        Sphere(4.15, mode=Mode.SUBTRACT)
    add(ac_part.solid(), mode=Mode.SUBTRACT)
    add(b_part.solid(), mode=Mode.SUBTRACT)
    with Locations((0.0, 0.0, 15.0)):
        Cylinder(3.3, 32.0, mode=Mode.SUBTRACT)

result = manifold.solid()
