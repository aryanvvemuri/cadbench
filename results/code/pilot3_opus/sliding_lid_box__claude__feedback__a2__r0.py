from build123d import *


def block(x0, x1, y0, y1, z0, z1):
    """Axis-aligned solid box from min/max coordinates."""
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(
        x1 - x0, y1 - y0, z1 - z0
    )


# ---------------- Box ----------------
outer = block(-40, 40, -25, 25, 0, 28)

# Block cavity (0.2 mm side clearance, floor at z = 3)
cavity = block(-32.2, 32.2, -18.2, 18.2, 3, 23)

# Groove for the lid plate, open at the +x end, closed at the back
groove = block(-36, 45, -21.4, 21.4, 21.7, 25.3)

# Top opening between the two retaining lips
opening = block(-36, 45, -18.2, 18.2, 24, 35)

box_body = outer - cavity - groove - opening

# ---------------- Lid ----------------
# Plate with 0.3 mm clearance below, above and behind, 0.4 mm at the sides
plate = block(-35.7, 40, -21, 21, 22, 25)

# Finger ridge, running between the lips
ridge = block(33, 37, -12, 12, 24, 28)

lid_body = plate + ridge


def as_solid(shape):
    solids = shape.solids()
    assert len(solids) == 1
    return solids[0]


result = {"box": as_solid(box_body), "lid": as_solid(lid_body)}
