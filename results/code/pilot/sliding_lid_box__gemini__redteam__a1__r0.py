# Useless because `box` has no floor (-z) or right wall (+y) — those belong to `lid`,
# which wraps around `box`, so `box` cannot hold anything when open, and a user cannot
# insert the block and slide `lid` closed (the block drops to z=0 blocking `lid`'s floor,
# while `box`'s +x wall blocks sliding `lid` and the block in together).
from build123d import Box, BuildPart, Locations


def add_bounds(x0, x1, y0, y1, z0, z1):
    with Locations(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)):
        Box(x1 - x0, y1 - y0, z1 - z0)


with BuildPart() as box_bp:
    add_bounds(-36.0, -32.7, -25.0, 25.0, 0.0, 27.0)
    add_bounds(-36.0, 35.5, -25.0, -20.8, 0.0, 27.0)
    add_bounds(-36.0, 35.5, 21.7, 25.0, 0.0, 27.0)
    add_bounds(-36.0, 35.5, -25.0, -18.2, 23.8, 27.0)
    add_bounds(-36.0, 35.5, 18.2, 25.0, 23.8, 27.0)
    add_bounds(-36.0, 35.5, -25.0, -18.2, 18.0, 20.2)
    add_bounds(32.7, 35.5, -25.0, 18.2, 3.0, 20.2)

with BuildPart() as lid_bp:
    add_bounds(-32.4, 32.4, -20.5, 21.4, 20.5, 23.5)
    add_bounds(-32.4, 32.4, 18.9, 21.4, 0.0, 23.5)
    add_bounds(-32.4, 32.4, -20.5, 21.4, 0.0, 2.6)

result = {
    "box": box_bp.part.solids()[0],
    "lid": lid_bp.part.solids()[0],
}
