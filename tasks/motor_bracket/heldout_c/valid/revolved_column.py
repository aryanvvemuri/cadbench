"""Waisted turned column behind a hexagon-like face plate, on a three-lobed foot."""
from build123d import *


def cyl_y(x, z, r, y0, y1):
    return Solid.make_cylinder(r, y1 - y0, Plane(origin=(x, y0, z), x_dir=(1, 0, 0), z_dir=(0, 1, 0)))


disc = lambda x, y, r: Pos(x, y, 0) * Cylinder(r, 5.8, align=(Align.CENTER, Align.CENTER, Align.MIN))
foot = disc(0, 14, 14.0)
for s in (-1, 1):
    foot += disc(s * 25, 25, 8.5)
    a, b = Vector(s * 6, 14, 2.9), Vector(s * 25, 25, 2.9)
    d = b - a
    foot += Pos(*(a + d * 0.5)) * Rot(0, 0, s * 30.07 if s > 0 else -30.07) * Box(d.length, 11, 5.8)
foot += Pos(0, 7, 2.9) * Box(28, 14, 5.8)

# turned column: waisted profile revolved about a vertical axis at y = 10
with BuildSketch(Plane.XZ) as pr:
    with BuildLine():
        Line((0, 4.0), (11.5, 4.0))
        Line((11.5, 4.0), (11.5, 6.5))
        ThreePointArc((11.5, 6.5), (8.6, 16.0), (9.6, 26.0))
        Line((9.6, 26.0), (0, 26.0))
        Line((0, 26.0), (0, 4.0))
    make_face()
column = Pos(0, 9.8, 0) * revolve(pr.sketch, axis=Axis.Z)

plate_pts = [(-10, 20), (10, 20), (22, 31), (22, 40), (14, 46.4), (-14, 46.4), (-22, 40), (-22, 31)]
plate = extrude(make_face(Polyline(*[(x, 0, z) for x, z in plate_pts], close=True)), amount=5.0, dir=(0, 1, 0))

body = foot + column + plate
body &= Box(70, 45, 60, align=(Align.CENTER, Align.MIN, Align.MIN))
body -= cyl_y(0, 35, 7.8, -1, 46)
for s in (-1, 1):
    body -= cyl_y(s * 15, 35, 2.25, -1, 46)
    body -= cyl_y(s * 15, 35, 4.5, 5.0, 46)
    body -= Pos(s * 25, 25, -1) * Cylinder(2.75, 12, align=(Align.CENTER, Align.CENTER, Align.MIN))
    body -= Pos(s * 25, 25, 5.8) * Cylinder(5.8, 56, align=(Align.CENTER, Align.CENTER, Align.MIN))

result = body.solids()[0]
