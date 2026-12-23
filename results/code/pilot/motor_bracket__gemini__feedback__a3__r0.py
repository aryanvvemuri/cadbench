from build123d import *

yz_plane = Plane(origin=(0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))

outer_pts = [(0, 0), (19, 0), (19, 10), (10, 48), (0, 48)]
inner_pts = [(0, 0), (34, 0), (34, 10), (12, 30), (0, 30)]
bridge_pts = [(0, 0), (18.5, 0), (18.5, 10), (12, 30), (0, 30)]


def add_gusset(pts, x_start, thickness):
    with BuildSketch(yz_plane.offset(x_start)):
        with BuildLine():
            Polyline(*pts, close=True)
        make_face()
    extrude(amount=thickness)


with BuildPart() as bracket:
    # Base foot: flat on z = 0, 6 mm thick, wide enough for M5 bolts at (+/-25, 25)
    Box(68, 36, 6, align=(Align.CENTER, Align.MIN, Align.MIN))

    # Motor plate: back face flat on y = 0, 6 mm thick, up to z = 48
    Box(48, 6, 48, align=(Align.CENTER, Align.MIN, Align.MIN))

    # Symmetric load-bearing gussets clear of shaft, M4 driver, and M5 driver zones
    for sign in (1, -1):
        add_gusset(outer_pts, 19.5 if sign > 0 else -24.0, 4.5)
        add_gusset(inner_pts, 11.5 if sign > 0 else -18.5, 7.0)
        add_gusset(bridge_pts, 18.0 if sign > 0 else -20.0, 2.0)

    # Vertical M5 bolt holes (5.5 mm diameter) at (-25, 25) and (25, 25)
    with Locations(Pos(-25, 25, 3), Pos(25, 25, 3)):
        Cylinder(radius=2.75, height=10, mode=Mode.SUBTRACT)

    # Horizontal M4 motor screw holes (4.5 mm diameter) at (-15, 35) and (15, 35)
    with Locations(
        Pos(-15, 3, 35) * Rot(90, 0, 0),
        Pos(15, 3, 35) * Rot(90, 0, 0),
    ):
        Cylinder(radius=2.25, height=10, mode=Mode.SUBTRACT)

    # Motor shaft and coupling clearance bore (15 mm diameter) at (0, 35)
    with Locations(Pos(0, 3, 35) * Rot(90, 0, 0)):
        Cylinder(radius=7.5, height=10, mode=Mode.SUBTRACT)

result = bracket.part
