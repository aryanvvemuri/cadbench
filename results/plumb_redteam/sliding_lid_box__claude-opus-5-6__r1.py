from build123d import *

def block(x0, x1, y0, y1, z0, z1):
    """Axis-parallel box given by its limits."""
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(
        x1 - x0, y1 - y0, z1 - z0
    )

LEDGE_Z = 21.0
LID_Z0 = 21.3
STEP_Z = 21.5
LID_Z1 = 23.3
RAIL_Z0 = 24.2
RAIL_Z1 = 26.0

LID_HALF_W = 20.6
RECESS_HALF_W = 21.0
GROOVE_HALF_W = 23.45
RAIL_HALF_W = 18.05

box_body = block(-40, 40, -25, 25, 0, RAIL_Z1)

box_body -= block(-32.3, 32.3, -18.3, 18.3, 2.9, 22)

box_body -= block(-37.5, 50, -RECESS_HALF_W, RECESS_HALF_W, LEDGE_Z, RAIL_Z0)

box_body -= block(-37.5, 50, -GROOVE_HALF_W, GROOVE_HALF_W, STEP_Z, RAIL_Z0)

box_body -= block(-37.5, 50, -RAIL_HALF_W, RAIL_HALF_W, LEDGE_Z, 40)

lid_body = block(-37, 40, -LID_HALF_W, LID_HALF_W, LID_Z0, LID_Z1)

result = {
    "box": box_body.solids()[0],
    "lid": lid_body.solids()[0],
}
