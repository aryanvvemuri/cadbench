from build123d import *


def block(x0, x1, y0, y1, z0, z1):
    """Axis-aligned box from min/max coordinates."""
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(
        x1 - x0, y1 - y0, z1 - z0
    )


GAP = 0.25  # clearance between lid and box

# Outer envelope of the box
XO, YO, ZTOP = 39.0, 24.5, 29.0

# Cavity for the 64 x 36 x 17 block
XC, YC, ZFLOOR = 32.25, 18.25, 3.0

# Groove that captures the lid (open at the +x end)
GX0, GY, GZ0, GZ1 = -36.0, 21.25, 22.0, 26.0

# ---- Box ----
box = block(-XO, XO, -YO, YO, 0, ZTOP)
# Block cavity, up to the groove
box -= block(-XC, XC, -YC, YC, ZFLOOR, GZ0 + 1)
# Lid groove, running out through the +x end
box -= block(GX0, XO + 5, -GY, GY, GZ0, GZ1)
# Top opening between the retaining lips, also open at +x
box -= block(-XC, XO + 5, -YC, YC, GZ0 + 1, ZTOP + 5)

# ---- Lid ----
lid = block(GX0 + GAP, XO, -(GY - GAP), GY - GAP, GZ0 + GAP, GZ1 - GAP)
# Finger grip ridge, passes between the lips when sliding
lid += block(29, 33, -12, 12, GZ1 - GAP - 1, 28.5)

result = {
    "box": box.solid(),
    "lid": lid.solid(),
}
