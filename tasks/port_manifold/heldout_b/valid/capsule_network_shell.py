"""Skeletal shell: every passage is a capsule, its wall is the same capsule grown by 2.7 mm."""
from build123d import *

R = 3.5            # passage radius
W = 2.7            # wall
HUB = (3.0, 9.0, 13.5)


def seg(a, b, r):
    a, b = Vector(*a), Vector(*b)
    d = b - a
    return Solid.make_cylinder(r, d.length, Plane(origin=a, z_dir=d.normalized()))


def ball(p, r):
    return Pos(*p) * Sphere(r)


nodes = {"A": (-19.5, -8, 10), "B": (19.5, 8, 20), "C": (0, 11, 21), "M": (-12, 2, 11)}
edges = [("A", "M"), ("M", HUB), ("B", HUB), ("C", HUB)]

fluid_parts, shell_parts = [], []
for a, b in edges:
    a = nodes.get(a, a) if isinstance(a, str) else a
    b = nodes.get(b, b) if isinstance(b, str) else b
    fluid_parts.append(seg(a, b, R))
    shell_parts.append(seg(a, b, R + W))
for p, r in [(nodes["A"], 4.0), (nodes["B"], 4.0), (nodes["C"], 4.0), (nodes["M"], R), (HUB, 5.2)]:
    fluid_parts.append(ball(p, r))
    shell_parts.append(ball(p, r + W))

# port bores (8 mm) and their sealing bosses
fluid_parts += [seg((-30, -8, 10), nodes["A"], 4.0), seg((30, 8, 20), nodes["B"], 4.0),
                seg((0, 11, 30), nodes["C"], 4.0)]
shell_parts += [seg((-30, -8, 10), (-18.5, -8, 10), 8.0), seg((30, 8, 20), (18.5, 8, 20), 8.0),
                seg((0, 11, 30), (0, 11, 20), 8.0)]

# base plate, bolt boss and posts that tie the tubes down
with BuildSketch() as bs:
    RectangleRounded(50, 35, 4)
    with Locations((0, -17.5)):
        Rectangle(14, 9, mode=Mode.SUBTRACT)
shell_parts.append(extrude(bs.sketch, amount=4.6))
shell_parts.append(Pos(0, -6, 0) * Cylinder(7.0, 9, align=(Align.CENTER, Align.CENTER, Align.MIN)))
for x, y, top in [(-21, -8, 8), (3, 9, 10), (19.5, 8, 16), (-12, 2, 8)]:
    shell_parts.append(Pos(x, y, 0) * Cylinder(4.0, top, align=(Align.CENTER, Align.CENTER, Align.MIN)))

body = shell_parts[0].fuse(*shell_parts[1:])
body -= Pos(0, -6, 9) * Cylinder(5.75, 40, align=(Align.CENTER, Align.CENTER, Align.MIN))
body -= Pos(0, -6, 10) * Cylinder(3.3, 40)
fluid = fluid_parts[0].fuse(*fluid_parts[1:])
body -= fluid
# trim to the envelope
body = body & Box(60, 40, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

result = body.solids()[0]
