from build123d import Align, Box, Pos

# Overall outer envelope (mm)
OUTER_HX = 40.0        # x in [-40, 40]
OUTER_HY = 25.0        # y in [-25, 25]
TOTAL_H = 30.0         # z in [0, 30]

# Cavity holding the block (block is x in [-32, 32], y in [-18, 18], z in [3, 20])
CAVITY_HX = 32.2       # x in [-32.2, 32.2] -> 0.2 mm clearance each end
CAVITY_HY = 18.2       # y in [-18.2, 18.2] -> 0.2 mm clearance each side
FLOOR_Z = 2.9          # 2.9 mm floor, 0.1 mm clearance beneath block

# Three-sided sliding groove (left, right, and back)
GROOVE_Z0 = 22.5       # groove floor and front wall top
GROOVE_Z1 = 26.5       # groove ceiling (4.0 mm groove height)
GROOVE_HY = 22.5       # groove outer half-width (2.5 mm outer side walls)
GROOVE_X_BACK = -35.3  # groove back wall (4.7 mm back wall behind groove)

# Uniform closed clearance between lid and box
GAP = 0.3

# Overcut margin so cutting tools extend cleanly beyond outer faces
OVER = 2.0

# --- Box ---
outer = Pos(-OUTER_HX, 0.0, 0.0) * Box(
    2.0 * OUTER_HX,
    2.0 * OUTER_HY,
    TOTAL_H,
    align=(Align.MIN, Align.CENTER, Align.MIN),
)

cavity = Pos(-CAVITY_HX, 0.0, FLOOR_Z) * Box(
    2.0 * CAVITY_HX,
    2.0 * CAVITY_HY,
    TOTAL_H - FLOOR_Z + OVER,
    align=(Align.MIN, Align.CENTER, Align.MIN),
)

groove = Pos(GROOVE_X_BACK, 0.0, GROOVE_Z0) * Box(
    OUTER_HX + OVER - GROOVE_X_BACK,
    2.0 * GROOVE_HY,
    GROOVE_Z1 - GROOVE_Z0,
    align=(Align.MIN, Align.CENTER, Align.MIN),
)

groove_mid_z = 0.5 * (GROOVE_Z0 + GROOVE_Z1)
front_opening = Pos(CAVITY_HX - OVER, 0.0, groove_mid_z) * Box(
    OUTER_HX + OVER - (CAVITY_HX - OVER),
    2.0 * CAVITY_HY,
    TOTAL_H - groove_mid_z + OVER,
    align=(Align.MIN, Align.CENTER, Align.MIN),
)

box_part = (outer - cavity - groove - front_opening).clean()
box = box_part.solids()[0]

# --- Lid ---
lid_tongue_x0 = GROOVE_X_BACK + GAP
lid_tongue_z0 = GROOVE_Z0 + GAP
lid_tongue_z1 = GROOVE_Z1 - GAP

lid_tongue = Pos(lid_tongue_x0, 0.0, lid_tongue_z0) * Box(
    OUTER_HX - lid_tongue_x0,
    2.0 * (GROOVE_HY - GAP),
    lid_tongue_z1 - lid_tongue_z0,
    align=(Align.MIN, Align.CENTER, Align.MIN),
)

lid_deck_x0 = -CAVITY_HX + GAP
lid_deck = Pos(lid_deck_x0, 0.0, groove_mid_z) * Box(
    OUTER_HX - lid_deck_x0,
    2.0 * (CAVITY_HY - GAP),
    TOTAL_H - groove_mid_z,
    align=(Align.MIN, Align.CENTER, Align.MIN),
)

lid_part = (lid_tongue + lid_deck).clean()
lid = lid_part.solids()[0]

result = {"box": box, "lid": lid}
