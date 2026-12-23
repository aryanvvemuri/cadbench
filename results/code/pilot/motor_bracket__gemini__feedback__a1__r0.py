from build123d import (
    Align,
    Box,
    BuildLine,
    BuildPart,
    BuildSketch,
    Cylinder,
    Locations,
    Mode,
    Plane,
    Polyline,
    extrude,
    make_face,
)

with BuildPart() as bracket:
    # Base foot: x in [-34, 34], y in [0, 35], z in [0, 6]
    with Locations((0, 17.5, 0)):
        Box(68, 35, 6, align=(Align.CENTER, Align.CENTER, Align.MIN))

    # Vertical motor plate: x in [-26, 26], y in [0, 6], z in [0, 48]
    with Locations((0, 0, 0)):
        Box(52, 6, 48, align=(Align.CENTER, Align.MIN, Align.MIN))

    # Two load-bearing gussets: x in [-18.5, -8.0] and [8.0, 18.5]
    # Stay clear of shaft (r=7.0 at x=0), bolts (r=5.5 at x=+-25), and screws (z>=31 at y>=8)
    for x_start in (-18.5, 8.0):
        with BuildSketch(Plane.YZ.offset(x_start)):
            with BuildLine():
                Polyline(
                    (2, 2),
                    (32, 2),
                    (32, 10),
                    (14, 29.5),
                    (2, 29.5),
                    close=True,
                )
            make_face()
        extrude(amount=10.5)

    # Two M5 bolt holes through the foot at (-25, 25) and (25, 25), diameter 5.5 mm
    with Locations((-25, 25, 3), (25, 25, 3)):
        Cylinder(radius=2.75, height=10, mode=Mode.SUBTRACT)

    # Two M4 motor screw holes through the plate at (-15, 35) and (15, 35), diameter 4.5 mm
    with Locations((-15, 3, 35), (15, 3, 35)):
        Cylinder(radius=2.25, height=10, rotation=(90, 0, 0), mode=Mode.SUBTRACT)

    # Motor shaft and coupling clearance hole through the plate at (0, 35), diameter 14.5 mm (> 14 mm)
    with Locations((0, 3, 35)):
        Cylinder(radius=7.25, height=10, rotation=(90, 0, 0), mode=Mode.SUBTRACT)

solids = bracket.part.solids()
assert len(solids) == 1
result = solids[0]
