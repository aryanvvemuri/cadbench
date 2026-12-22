"""Broken motor bracket (honest engineering mistake): stiffening gussets centered at x = +/-25
extend across the M5 bolt holes at (+/-25, 25), violating Requirement 3 (bolt driver column
from z = 8 to z = 60 and flat 10 mm landing around each bolt hole)."""

from build123d import *

with BuildPart() as bp:
    # Base foot z = 0..6
    with BuildSketch(Plane.XY):
        with Locations((0, 17)):
            RectangleRounded(70, 34, 4)
    extrude(amount=6)

    # Motor plate y = 0..6 (wide enough to back the gussets cleanly)
    with BuildSketch(Plane.XZ):
        with Locations((0, 22)):
            Rectangle(60, 44)
    extrude(amount=-6)

    # Mistake: triangular side gussets placed directly inline with x = +/-25 up to y = 30
    for sx in (-25, 25):
        with BuildSketch(Plane.YZ.offset(sx - 3)):
            Polygon((4, 4), (30, 4), (30, 6), (6, 35), (4, 35))
        extrude(amount=6)

    # Shaft bore and M4 screw holes
    with Locations(Plane.XZ.offset(-7)):
        with Locations((0, 35)):
            Cylinder(8.0, 8, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
        with Locations((-15, 35), (15, 35)):
            Cylinder(2.25, 8, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

    # M5 bolt holes through the foot only (blocked above by gussets)
    with Locations(Plane.XY.offset(-1)):
        with Locations((-25, 25), (25, 25)):
            Cylinder(2.75, 8, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

result = bp.part
