"""Classic angle bracket: flat foot, upright motor plate, two triangular gussets."""
from build123d import *

lo = (Align.CENTER, Align.MIN, Align.MIN)
foot = Pos(0, 0, 0) * Box(65, 36, 5.0, align=lo)
plate = Box(46.4, 5.0, 45.85, align=lo)
plate = chamfer(plate.edges().filter_by(Axis.Y).group_by(Axis.Z)[-1], 2.0)
body = foot + plate

# gussets: right triangles in the YZ plane, outboard of the motor screws
for x0 in (-23.2, 19.8):
    tri = make_face(Polyline((x0, 4.0, 4.0), (x0, 19.0, 4.0), (x0, 4.0, 32.0), close=True))
    body += extrude(tri, amount=3.4, dir=(1, 0, 0))

for sx in (-1, 1):
    body -= Pos(sx * 25, 25, -1) * Cylinder(2.75, 12, align=(Align.CENTER, Align.CENTER, Align.MIN))
    body -= Pos(sx * 15, -1, 35) * Rot(-90, 0, 0) * Cylinder(2.25, 12, align=(Align.CENTER, Align.CENTER, Align.MIN))
body -= Pos(0, -1, 35) * Rot(-90, 0, 0) * Cylinder(7.6, 14, align=(Align.CENTER, Align.CENTER, Align.MIN))

result = body.solids()[0]
