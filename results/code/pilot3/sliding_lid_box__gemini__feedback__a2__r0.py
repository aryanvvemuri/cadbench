from build123d import Align, Box, Pos


def make_box(x0, x1, y0, y1, z0, z1):
    return Pos(x0, y0, z0) * Box(
        x1 - x0,
        y1 - y0,
        z1 - z0,
        align=(Align.MIN, Align.MIN, Align.MIN),
    )


# Envelope: x in [-40, 40], y in [-25, 25], z in [0, 30]
# Block:    x in [-32, 32], y in [-18, 18], z in [3, 20]
X_OUT = 40.0
Y_OUT = 25.0
Z_MAX = 30.0

FLOOR_Z = 3.0
CAV_X = 32.6
CAV_Y = 18.4

LEDGE_Z = 20.6
GROOVE_Y = 23.0
LIP_Z = 25.6

CLEAR = 0.4

# Box: open-topped lower shell with -x back wall and side T-slot rails open at +x
base = make_box(-X_OUT, X_OUT, -Y_OUT, Y_OUT, 0.0, LEDGE_Z) - make_box(
    -CAV_X, CAV_X, -CAV_Y, CAV_Y, FLOOR_Z, LEDGE_Z + 1.0
)
back_top = make_box(-X_OUT, -CAV_X, -Y_OUT, Y_OUT, LEDGE_Z, Z_MAX)
outer_neg = make_box(-CAV_X, X_OUT, -Y_OUT, -GROOVE_Y, LEDGE_Z, LIP_Z)
outer_pos = make_box(-CAV_X, X_OUT, GROOVE_Y, Y_OUT, LEDGE_Z, LIP_Z)
lip_neg = make_box(-CAV_X, X_OUT, -Y_OUT, -CAV_Y, LIP_Z, Z_MAX)
lip_pos = make_box(-CAV_X, X_OUT, CAV_Y, Y_OUT, LIP_Z, Z_MAX)

box_body = (base + back_top + outer_neg + outer_pos + lip_neg + lip_pos).clean()

# Lid: inverted T-section sliding smoothly along +x with 0.4 mm clearance everywhere
lid_x0 = -CAV_X + CLEAR
lid_flange_y = GROOVE_Y - CLEAR
lid_neck_y = CAV_Y - CLEAR
lid_z0 = LEDGE_Z + CLEAR
lid_z1 = LIP_Z - CLEAR

flange = make_box(lid_x0, X_OUT, -lid_flange_y, lid_flange_y, lid_z0, lid_z1)
neck = make_box(lid_x0, X_OUT, -lid_neck_y, lid_neck_y, lid_z1, Z_MAX)

lid_body = (flange + neck).clean()

result = {
    "box": box_body.solids()[0],
    "lid": lid_body.solids()[0],
}
