from build123d import (
    Align,
    Box,
    BuildPart,
    BuildSketch,
    Circle,
    Cylinder,
    Locations,
    Mode,
    Plane,
    Polygon,
    extrude,
)

# Key dimensions (mm)
half_w = 34.0        # x in [-34, 34] (inside [-35, 35])
foot_t = 7.5         # 4 to 8 mm required at M5 bolts
plate_t = 7.5        # 4 to 8 mm required at M4 screws
plate_h = 48.0       # z up to 48 (inside [0, 60])
base_depth = 38.0    # y up to 38 (inside [0, 45])
block_h = 26.0       # below shaft clearance (z>=28) and screw clearance (z>=31)

# Bolt pocket bounds leave >= 1.5 mm radial clearance outside d=11 mm driver column
# centered at (+/-25, 25), and leave a 6 mm rear wall (y=32..38) and 36 mm central
# pedestal (x=-18..18) for high rigidity.
pocket_x_inner = 18.0
pocket_y_min = 18.0
pocket_y_max = 32.0

# Outer upper buttresses start at |x|=22 (3 mm clear of d=8 mm screw driver columns
# centered at x=+/-15) with a 45 deg top slope (all corners >= 45 deg).
buttress_pts = [
    (7.0, 25.5),
    (pocket_y_min, 25.5),
    (pocket_y_min, 29.5),
    (7.0, 40.5),
]

# Motor plate outline in (x, z) with 5 mm 45 deg top corner chamfers
plate_pts = [
    (-half_w, 0.0),
    (half_w, 0.0),
    (half_w, plate_h - 5.0),
    (half_w - 5.0, plate_h),
    (-(half_w - 5.0), plate_h),
    (-half_w, plate_h - 5.0),
]

# Planes with explicit axes:
# xz_plane: u -> +X, v -> +Z, normal (extrude dir) -> -Y
xz_plate_plane = Plane(origin=(0.0, plate_t, 0.0), x_dir=(1.0, 0.0, 0.0), z_dir=(0.0, -1.0, 0.0))
xz_hole_plane = Plane(origin=(0.0, plate_t + 1.0, 0.0), x_dir=(1.0, 0.0, 0.0), z_dir=(0.0, -1.0, 0.0))

# yz_planes: u -> +Y, v -> +Z, normal (extrude dir) -> +X
yz_left_plane = Plane(origin=(-half_w, 0.0, 0.0), x_dir=(0.0, 1.0, 0.0), z_dir=(1.0, 0.0, 0.0))
yz_right_plane = Plane(origin=(22.0, 0.0, 0.0), x_dir=(0.0, 1.0, 0.0), z_dir=(1.0, 0.0, 0.0))

with BuildPart() as bp:
    # 1. Vertical motor plate (y = 0 to 7.5, z = 0 to 48)
    with BuildSketch(xz_plate_plane):
        Polygon(*plate_pts, align=None)
    extrude(amount=plate_t)

    # 2. Lower stiff block / foot (y = 7.0 to 38.0, z = 0 to 26.0; overlaps plate by 0.5 mm)
    with Locations((-half_w, 7.0, 0.0)):
        Box(
            2.0 * half_w,
            base_depth - 7.0,
            block_h,
            align=(Align.MIN, Align.MIN, Align.MIN),
        )

    # 3. Outer upper buttresses (|x| = 22 to 34, y = 7.5 to 18.0, z = 26.0 to 40.0)
    with BuildSketch(yz_left_plane):
        Polygon(*buttress_pts, align=None)
    extrude(amount=half_w - 22.0)

    with BuildSketch(yz_right_plane):
        Polygon(*buttress_pts, align=None)
    extrude(amount=half_w - 22.0)

    # 4. Subtract left and right bolt pockets down to foot top (z = 7.5)
    pocket_w = half_w - pocket_x_inner + 1.0  # overshoot past +/-half_w
    pocket_d = pocket_y_max - pocket_y_min
    pocket_h = block_h - foot_t + 1.0
    with Locations(
        (-(half_w + 1.0), pocket_y_min, foot_t),
        (pocket_x_inner, pocket_y_min, foot_t),
    ):
        Box(pocket_w, pocket_d, pocket_h, align=(Align.MIN, Align.MIN, Align.MIN), mode=Mode.SUBTRACT)

    # 5. Subtract vertical M5 bolt holes (d = 5.5 mm) at (-25, 25) and (25, 25)
    with Locations((-25.0, 25.0, -1.0), (25.0, 25.0, -1.0)):
        Cylinder(
            radius=2.75,
            height=foot_t + 2.0,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
            mode=Mode.SUBTRACT,
        )

    # 6. Subtract M4 screw holes (d = 4.5 mm) at (-15, 35) and (15, 35)
    #    and motor shaft clearance hole (d = 14.4 mm >= 14 mm) at (0, 35)
    with BuildSketch(xz_hole_plane):
        with Locations((-15.0, 35.0), (15.0, 35.0)):
            Circle(radius=2.25)
        with Locations((0.0, 35.0)):
            Circle(radius=7.2)
    extrude(amount=plate_t + 2.0, mode=Mode.SUBTRACT)

result = bp.part.solid()
