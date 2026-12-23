# Useless because `lid` is a completely sealed, 6-sided closed hollow shell with
# zero openings—a user can never insert the block into `lid` or remove it—while
# `box` is just an open-ended outer rail frame with no floor, no +x wall, and no
# enclosure around the block.
from build123d import Box, BuildPart, Locations, Mode


def add_bounds(x0, x1, y0, y1, z0, z1, mode=Mode.ADD):
    with Locations(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)):
        Box(x1 - x0, y1 - y0, z1 - z0, mode=mode)


with BuildPart() as box_bp:
    add_bounds(-38.0, -35.0, -25.0, 25.0, 0.0, 25.5)
    add_bounds(-38.0, 38.0, -25.0, -23.0, 0.0, 25.5)
    add_bounds(-38.0, 38.0, 23.0, 25.0, 0.0, 25.5)
    add_bounds(-38.0, 38.0, -25.0, -21.0, 0.0, 2.8)
    add_bounds(-38.0, 38.0, 21.0, 25.0, 0.0, 2.8)
    add_bounds(-38.0, 38.0, -25.0, -18.2, 23.0, 25.5)
    add_bounds(-38.0, 38.0, 18.2, 25.0, 23.0, 25.5)

with BuildPart() as lid_bp:
    add_bounds(-34.8, 34.8, -20.8, 20.8, 0.2, 22.8)
    add_bounds(-34.8, 34.8, -22.8, 22.8, 3.0, 5.5)
    add_bounds(-32.5, 32.5, -18.5, 18.5, 2.5, 20.5, mode=Mode.SUBTRACT)

result = {
    "box": box_bp.part.solids()[0],
    "lid": lid_bp.part.solids()[0],
}
