from build123d import (
    BuildPart,
    BuildSketch,
    Cylinder,
    Locations,
    Mode,
    Plane,
    Polygon,
    extrude,
)

# Key dimensions (mm)
foot_half_w = 35.0
foot_d = 36.0
foot_t = 6.0
foot_chamfer = 6.0

plate_half_w = 28.0
plate_t = 6.0
plate_h = 48.0
plate_chamfer = 5.0

bolt_x = 25.0
bolt_y = 25.0
bolt_d = 5.5

screw_x = 15.0
screw_z = 35.0
screw_d = 4.5

shaft_z = 35.0
shaft_clear_d = 15.0  # > 14 mm required; leaves >= 5.25 mm walls

gusset_t = 6.0

with BuildPart() as bracket:
    # 1. Foot slab sitting flat on z = 0 (x in [-35, 35], y in [0, 36], z in [0, 6])
    with BuildSketch(Plane.XY):
        Polygon(
            (-foot_half_w, 0.0),
            (foot_half_w, 0.0),
            (foot_half_w, foot_d - foot_chamfer),
            (foot_half_w - foot_chamfer, foot_d),
            (-(foot_half_w - foot_chamfer), foot_d),
            (-foot_half_w, foot_d - foot_chamfer),
            align=None,
        )
    extrude(amount=foot_t)

    # 2. Motor plate flat on y = 0 (x in [-28, 28], y in [0, 6], z in [0, 48])
    with BuildSketch(Plane.XZ.offset(-plate_t)):
        Polygon(
            (-plate_half_w, 0.0),
            (plate_half_w, 0.0),
            (plate_half_w, plate_h - plate_chamfer),
            (plate_half_w - plate_chamfer, plate_h),
            (-(plate_half_w - plate_chamfer), plate_h),
            (-plate_half_w, plate_h - plate_chamfer),
            align=None,
        )
    extrude(amount=plate_t)

    # 3. Outer tall gussets in front of bolt clearance columns (|x| in [22, 28], y <= 18)
    # Leaves >= 1.5 mm gap to Ø11 bolt driver column and >= 3.0 mm gap to Ø8 screw driver column.
    for x_start in (-28.0, 22.0):
        with BuildSketch(Plane.YZ.offset(x_start)):
            Polygon(
                (plate_t - 1.0, foot_t - 1.0),
                (18.0, foot_t - 1.0),
                (18.0, 10.0),
                (10.0, 38.0),
                (plate_t - 1.0, 38.0),
                align=None,
            )
        extrude(amount=gusset_t)

    # 4. Inner direct-load ribs below the motor screws (|x| in [11, 17], y up to 36, z <= 29)
    # Leaves >= 2.5 mm gap to Ø11 bolt driver column, >= 2.0 mm gap to Ø8 screw driver column,
    # and >= 4.0 mm gap to Ø14 shaft clearance cylinder.
    for x_start in (-17.0, 11.0):
        with BuildSketch(Plane.YZ.offset(x_start)):
            Polygon(
                (plate_t - 1.0, foot_t - 1.0),
                (foot_d, foot_t - 1.0),
                (foot_d, 10.0),
                (10.0, 29.0),
                (plate_t - 1.0, 29.0),
                align=None,
            )
        extrude(amount=gusset_t)

    # 5. Vertical M5 bolt holes through the foot
    with Locations((-bolt_x, bolt_y, foot_t / 2.0), (bolt_x, bolt_y, foot_t / 2.0)):
        Cylinder(radius=bolt_d / 2.0, height=foot_t + 4.0, mode=Mode.SUBTRACT)

    # 6. Horizontal M4 screw holes through the motor plate (parallel to Y)
    with Locations((-screw_x, plate_t / 2.0, screw_z), (screw_x, plate_t / 2.0, screw_z)):
        Cylinder(
            radius=screw_d / 2.0,
            height=plate_t + 4.0,
            rotation=(90.0, 0.0, 0.0),
            mode=Mode.SUBTRACT,
        )

    # 7. Clear shaft / coupling passage along Y at (x = 0, z = 35)
    with Locations((0.0, 22.5, shaft_z)):
        Cylinder(
            radius=shaft_clear_d / 2.0,
            height=49.0,
            rotation=(90.0, 0.0, 0.0),
            mode=Mode.SUBTRACT,
        )

result = bracket.part
