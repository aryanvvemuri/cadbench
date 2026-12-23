from build123d import (
    Align,
    Box,
    BuildPart,
    Cylinder,
    Mode,
    Plane,
    Pos,
    Sphere,
    Vector,
    add,
)


def pipe_segment(p1: tuple[float, float, float], p2: tuple[float, float, float], radius: float):
    v1 = Vector(p1)
    v2 = Vector(p2)
    diff = v2 - v1
    plane = Plane(origin=v1, z_dir=diff.normalized())
    return plane.location * Cylinder(
        radius, diff.length, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )


r_port = 4.0  # 8.0 mm diameter ports and internal passages
r_bolt = 3.3  # 6.6 mm diameter M6 mounting bolt through-hole

cutters = [
    # Port A: opens on x = -30 at (y=-8, z=10), straight along +x, routes around bolt hole to Port C
    pipe_segment((-31, -8, 10), (-14, -8, 10), r_port),
    Pos(-14, -8, 10) * Sphere(r_port),
    pipe_segment((-14, -8, 10), (-14, 11, 10), r_port),
    Pos(-14, 11, 10) * Sphere(r_port),
    pipe_segment((-14, 11, 10), (0, 11, 10), r_port),
    Pos(0, 11, 10) * Sphere(r_port),
    # Port B: opens on x = 30 at (y=8, z=20), straight along -x, routes to Port C below its 8 mm bore
    pipe_segment((31, 8, 20), (19, 8, 20), r_port),
    Pos(19, 8, 20) * Sphere(r_port),
    pipe_segment((19, 8, 20), (0, 11, 16), r_port),
    # Port C: opens on z = 30 at (x=0, y=11), straight along -z to join Port B (z=16) and Port A (z=10)
    pipe_segment((0, 11, 31), (0, 11, 10), r_port),
    # M6 vertical bolt through-hole centred at (x=0, y=0) from z = 0 to z = 30
    pipe_segment((0, 0, -1), (0, 0, 31), r_bolt),
]

with BuildPart() as manifold:
    Box(60, 40, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))
    for cutter in cutters:
        add(cutter, mode=Mode.SUBTRACT)

result = manifold.solid()
