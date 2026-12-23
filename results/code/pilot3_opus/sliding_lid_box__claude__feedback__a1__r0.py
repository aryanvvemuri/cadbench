from build123d import *


def block(x0, x1, y0, y1, z0, z1):
    """Axis-aligned box from min/max coordinates."""
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(
        x1 - x0, y1 - y0, z1 - z0
    )


# Main dimensions
TOP = 28.5            # top of the box side rails
CLR = 0.3             # clearance between lid and box
LID_Z0, LID_Z1 = 22.0, 25.0
LID_Y = 21.0          # lid half width
LID_X0, LID_X1 = -36.0, 40.0
CAV_X, CAV_Y = 32.3, 18.3   # cavity half sizes
FLOOR = 2.8

# ---------------- Box ----------------
box = block(-40, 40, -25, 25, 0, TOP)
# Block cavity, open at the top
box -= block(-CAV_X, CAV_X, -CAV_Y, CAV_Y, FLOOR, TOP + 5)
# Groove for the lid, open at the +x end, closed at the back
box -= block(LID_X0 - CLR, 45, -LID_Y - CLR, LID_Y + CLR,
             LID_Z0 - CLR, LID_Z1 + CLR)
# Top opening between the retaining lips, continued through the +x end
box -= block(-CAV_X, 45, -CAV_Y, CAV_Y, LID_Z0 - CLR, TOP + 5)

# ---------------- Lid ----------------
lid = block(LID_X0, LID_X1, -LID_Y, LID_Y, LID_Z0, LID_Z1)
# Finger ridge, overlapping the plate for a clean union
lid += block(30, 34, -10, 10, LID_Z1 - 1, LID_Z1 + 2.5)

result = {
    "box": box.solids()[0],
    "lid": lid.solids()[0],
}
