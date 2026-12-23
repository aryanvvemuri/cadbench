from build123d import Align, Box, BuildPart, Locations, Mode

# Overall envelope: x in [-40, 40], y in [-25, 25], z in [0, 30]
OUTER_X = 80.0
OUTER_Y = 50.0
OUTER_Z = 30.0

# Block space (must remain empty): x in [-32, 32], y in [-18, 18], z in [3, 20]
BLOCK_X = 64.0
BLOCK_Y = 36.0
BLOCK_Z_MIN = 3.0
BLOCK_Z_MAX = 20.0

# Clearances
BLOCK_CLEAR = 0.2  # lateral clearance around block inside box cavity
GAP = 0.4  # uniform closed clearance between box and lid (>= 0.1 mm, < 1 mm, << 3 mm)

# Box cavity & rail dimensions (all walls/flanges >= 2.0 mm thick)
CAVITY_X = BLOCK_X + 2 * BLOCK_CLEAR  # 64.4 -> x in [-32.2, 32.2]
CAVITY_Y = BLOCK_Y + 2 * BLOCK_CLEAR  # 36.4 -> y in [-18.2, 18.2]
RAIL_FLOOR_Z = BLOCK_Z_MAX + 0.2  # 20.2

SIDE_WALL_T = 2.0
FLANGE_OVERHANG = 2.8
FLANGE_T = 2.4
BACK_WALL_T = 5.0

GROOVE_HALF_Y = OUTER_Y / 2 - SIDE_WALL_T  # 23.0
TOP_OPEN_HALF_Y = GROOVE_HALF_Y - FLANGE_OVERHANG  # 20.2
GROOVE_TOP_Z = OUTER_Z - FLANGE_T  # 27.6
SLOT_X_MIN = -OUTER_X / 2 + BACK_WALL_T  # -35.0
SLOT_X_LEN = OUTER_X / 2 - SLOT_X_MIN + 1.0  # 76.0 (exits cleanly past x = +40)

# Lid dimensions (all sections >= 2.8 mm thick)
LID_X_MIN = SLOT_X_MIN + GAP  # -34.6
LID_X_MAX = OUTER_X / 2  # 40.0
LID_LEN = LID_X_MAX - LID_X_MIN  # 74.6
LID_Z_MIN = RAIL_FLOOR_Z + GAP  # 20.6
LID_Z_MAX = OUTER_Z  # 30.0
LID_MAIN_H = LID_Z_MAX - LID_Z_MIN  # 9.4
LID_MAIN_Y = 2 * (TOP_OPEN_HALF_Y - GAP)  # 39.6 -> y in [-19.8, 19.8]
LID_TONGUE_H = (GROOVE_TOP_Z - GAP) - LID_Z_MIN  # 6.6 -> z in [20.6, 27.2]
LID_TONGUE_Y = 2 * (GROOVE_HALF_Y - GAP)  # 45.2 -> y in [-22.6, 22.6]

with BuildPart() as box_bp:
    # Outer solid body
    Box(OUTER_X, OUTER_Y, OUTER_Z, align=(Align.CENTER, Align.CENTER, Align.MIN))

    # Main open-topped block cavity: x in [-32.2, 32.2], y in [-18.2, 18.2], z >= 3.0
    with Locations((0.0, 0.0, BLOCK_Z_MIN)):
        Box(
            CAVITY_X,
            CAVITY_Y,
            OUTER_Z - BLOCK_Z_MIN + 1.0,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
            mode=Mode.SUBTRACT,
        )

    # Sliding rail groove: x in [-35.0, 41.0], y in [-23.0, 23.0], z in [20.2, 27.6]
    with Locations((SLOT_X_MIN, 0.0, RAIL_FLOOR_Z)):
        Box(
            SLOT_X_LEN,
            2 * GROOVE_HALF_Y,
            GROOVE_TOP_Z - RAIL_FLOOR_Z,
            align=(Align.MIN, Align.CENTER, Align.MIN),
            mode=Mode.SUBTRACT,
        )

    # Top opening between overhanging rail flanges: x in [-35.0, 41.0], y in [-20.2, 20.2], z >= 27.0
    top_open_z_min = GROOVE_TOP_Z - 0.6
    with Locations((SLOT_X_MIN, 0.0, top_open_z_min)):
        Box(
            SLOT_X_LEN,
            2 * TOP_OPEN_HALF_Y,
            OUTER_Z - top_open_z_min + 1.0,
            align=(Align.MIN, Align.CENTER, Align.MIN),
            mode=Mode.SUBTRACT,
        )

with BuildPart() as lid_bp:
    # Upper main plate: x in [-34.6, 40.0], y in [-19.8, 19.8], z in [20.6, 30.0]
    with Locations((LID_X_MIN, 0.0, LID_Z_MIN)):
        Box(
            LID_LEN,
            LID_MAIN_Y,
            LID_MAIN_H,
            align=(Align.MIN, Align.CENTER, Align.MIN),
        )

    # Lower rail tongues: x in [-34.6, 40.0], y in [-22.6, 22.6], z in [20.6, 27.2]
    with Locations((LID_X_MIN, 0.0, LID_Z_MIN)):
        Box(
            LID_LEN,
            LID_TONGUE_Y,
            LID_TONGUE_H,
            align=(Align.MIN, Align.CENTER, Align.MIN),
        )

result = {
    "box": box_bp.part.solid(),
    "lid": lid_bp.part.solid(),
}
