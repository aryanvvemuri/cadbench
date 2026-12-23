from build123d import Align, Box, Pos


def make_box(
    x0: float, x1: float, y0: float, y1: float, z0: float, z1: float
) -> Box:
    return Pos(x0, y0, z0) * Box(
        x1 - x0,
        y1 - y0,
        z1 - z0,
        align=(Align.MIN, Align.MIN, Align.MIN),
    )


# Envelope and block space
OUTER_X, OUTER_Y, OUTER_Z = 40.0, 25.0, 30.0
BLOCK_X, BLOCK_Y = 32.0, 18.0
FLOOR_Z = 3.0

# Clearances and slot dimensions (all box walls >= 2.0 mm, all gaps = 0.5 mm)
BLOCK_CLEAR = 0.2
LID_CLEAR = 0.5
SLOT_Z0, SLOT_Z1 = 21.0, 27.5
SLOT_X0 = -38.0
SLOT_Y = 23.0

# Box with inner cavity, horizontal sliding-lid groove open at +x, and open top
box_outer = make_box(-OUTER_X, OUTER_X, -OUTER_Y, OUTER_Y, 0.0, OUTER_Z)
cavity = make_box(
    -(BLOCK_X + BLOCK_CLEAR),
    BLOCK_X + BLOCK_CLEAR,
    -(BLOCK_Y + BLOCK_CLEAR),
    BLOCK_Y + BLOCK_CLEAR,
    FLOOR_Z,
    22.0,
)
lid_slot = make_box(SLOT_X0, OUTER_X + 1.0, -SLOT_Y, SLOT_Y, SLOT_Z0, SLOT_Z1)
top_opening = make_box(
    -(BLOCK_X + BLOCK_CLEAR),
    OUTER_X + 1.0,
    -(BLOCK_Y + BLOCK_CLEAR),
    BLOCK_Y + BLOCK_CLEAR,
    27.0,
    OUTER_Z + 1.0,
)
box = (box_outer - cavity - lid_slot - top_opening).solids()[0]

# Sliding lid with recessed finger pull near +x edge (floor = 3.5 mm, front rim = 4.0 mm)
lid_outer = make_box(
    SLOT_X0 + LID_CLEAR,
    OUTER_X,
    -(SLOT_Y - LID_CLEAR),
    SLOT_Y - LID_CLEAR,
    SLOT_Z0 + LID_CLEAR,
    SLOT_Z1 - LID_CLEAR,
)
finger_pull = make_box(31.0, 36.0, -12.0, 12.0, 25.0, SLOT_Z1 + 0.5)
lid = (lid_outer - finger_pull).solids()[0]

result = {"box": box, "lid": lid}
