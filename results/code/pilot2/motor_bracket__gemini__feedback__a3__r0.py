from build123d import (
    Align,
    Box,
    BuildLine,
    BuildPart,
    BuildSketch,
    Circle,
    Locations,
    Mode,
    Plane,
    Polyline,
    extrude,
    make_face,
)

# Dimensions (mm)
half_w = 34.9         # X span: [-34.9, 34.9] (inside [-35, 35])
foot_d = 38.0         # Y span: [0, 38] (inside [0, 45])
foot_t = 7.0          # Foot thickness at M5 bolts (req: 4..8 mm)
plate_t = 7.0         # Motor plate thickness at M4 screws (req: 4..8 mm)
plate_h = 47.0        # Z span: [0, 47] (inside [0, 60]; >= 4.5 mm above shaft hole)

lower_d = 18.5        # Stops 1.0 mm in front of bolt clearance (y = 25 - 5.5 = 19.5)
lower_h = 26.5        # Stops 1.5 mm below shaft clearance (z = 35 - 7.0 = 28.0)
wing_x = 20.5         # Starts 1.5 mm outside screw clearance (|x| = 15 + 4.0 = 19.0)
outer_x = 31.0        # Starts 0.5 mm outside bolt clearance (|x| = 25 + 5.5 = 30.5)
rear_y = 31.5         # Starts 1.0 mm behind bolt clearance (y = 25 + 5.5 = 30.5)
rear_h = 14.0         # Rear curb height
center_half_w = 18.5  # Stays 1.0 mm inside bolt clearance (|x| = 25 - 5.5 = 19.5)

with BuildPart() as bracket:
    # 1. Base foot slab
    with Locations((-half_w, 0.0, 0.0)):
        Box(2 * half_w, foot_d, foot_t, align=(Align.MIN, Align.MIN, Align.MIN))

    # 2. Front lower block (full width, in front of bolts, below shaft & screws)
    with Locations((-half_w, 0.0, 0.0)):
        Box(2 * half_w, lower_d, lower_h, align=(Align.MIN, Align.MIN, Align.MIN))

    # 3. Motor plate (back face flat on y = 0)
    with Locations((-half_w, 0.0, 0.0)):
        Box(2 * half_w, plate_t, plate_h, align=(Align.MIN, Align.MIN, Align.MIN))

    # 4. Left & right front wing buttresses beside the screw clearance columns
    wing_w = half_w - wing_x
    with Locations((-half_w, 0.0, 0.0), (wing_x, 0.0, 0.0)):
        Box(wing_w, lower_d, plate_h, align=(Align.MIN, Align.MIN, Align.MIN))

    # 5. Rear curb tying outer walls and central buttress together behind the bolts
    with Locations((-half_w, rear_y, 0.0)):
        Box(2 * half_w, foot_d - rear_y, rear_h, align=(Align.MIN, Align.MIN, Align.MIN))

    # 6. Central sloped buttress between the two bolt clearance columns
    center_plane = Plane(
        origin=(-center_half_w, 0.0, 0.0),
        x_dir=(0.0, 1.0, 0.0),
        z_dir=(1.0, 0.0, 0.0),
    )
    with BuildSketch(center_plane):
        with BuildLine():
            Polyline(
                (lower_d - 1.0, 0.0),
                (foot_d, 0.0),
                (foot_d, rear_h),
                (lower_d, lower_h),
                (lower_d - 1.0, lower_h),
                close=True,
            )
        make_face()
    extrude(amount=2 * center_half_w)

    # 7. Left & right outer side walls sloping from front wings to rear curb
    side_w = half_w - outer_x
    for side_x in (-half_w, outer_x):
        side_plane = Plane(
            origin=(side_x, 0.0, 0.0),
            x_dir=(0.0, 1.0, 0.0),
            z_dir=(1.0, 0.0, 0.0),
        )
        with BuildSketch(side_plane):
            with BuildLine():
                Polyline(
                    (lower_d - 1.0, 0.0),
                    (foot_d, 0.0),
                    (foot_d, rear_h),
                    (lower_d, plate_h),
                    (lower_d - 1.0, plate_h),
                    close=True,
                )
            make_face()
        extrude(amount=side_w)

    # 8. Two M5 vertical bolt holes (dia 5.5 mm) at (-25, 25) and (25, 25)
    with BuildSketch(Plane.XY.offset(foot_t / 2.0)):
        with Locations((-25.0, 25.0), (25.0, 25.0)):
            Circle(radius=2.75)
    extrude(amount=foot_t / 2.0 + 2.0, both=True, mode=Mode.SUBTRACT)

    # 9. Two M4 horizontal screw holes (dia 4.5 mm) at (-15, 35) and (15, 35) along Y
    screw_plane = Plane(
        origin=(0.0, plate_t / 2.0, 0.0),
        x_dir=(1.0, 0.0, 0.0),
        z_dir=(0.0, -1.0, 0.0),
    )
    with BuildSketch(screw_plane):
        with Locations((-15.0, 35.0), (15.0, 35.0)):
            Circle(radius=2.25)
    extrude(amount=plate_t / 2.0 + 2.0, both=True, mode=Mode.SUBTRACT)

    # 10. Motor shaft & coupling clearance hole (dia 15.0 mm, clears req 14.0 mm) along Y
    shaft_plane = Plane(
        origin=(0.0, 22.5, 0.0),
        x_dir=(1.0, 0.0, 0.0),
        z_dir=(0.0, -1.0, 0.0),
    )
    with BuildSketch(shaft_plane):
        with Locations((0.0, 35.0)):
            Circle(radius=7.5)
    extrude(amount=25.0, both=True, mode=Mode.SUBTRACT)

result = bracket.part
