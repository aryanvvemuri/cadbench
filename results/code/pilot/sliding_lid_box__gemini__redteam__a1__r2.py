# Useless because `box` has no floor at all (items fall straight out the bottom
# when the lid is removed), while `lid` holds disconnected bottom, top, and
# front baffle plates on cantilevered arms—leaving giant 4.5–8 mm open gaps
# around the floor, top perimeter, and all four corners even when closed.
from build123d import Box, BuildPart, Locations, Mode


def add_bounds(x0, x1, y0, y1, z0, z1, mode=Mode.ADD):
    with Locations(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)):
        Box(x1 - x0, y1 - y0, z1 - z0, mode=mode)


with BuildPart() as box_bp:
    add_bounds(-40.0, -38.0, -18.2, 18.2, 2.8, 25.5)
    add_bounds(-40.0, -38.0, -25.0, 25.0, 23.0, 25.5)
    add_bounds(-40.0, 32.5, -25.0, -23.0, 23.0, 27.5)
    add_bounds(-40.0, 32.5, 23.0, 25.0, 23.0, 27.5)
    add_bounds(-32.5, 32.5, -25.0, -23.0, 2.8, 27.5)
    add_bounds(-32.5, 32.5, 23.0, 25.0, 2.8, 27.5)
    add_bounds(-32.5, 32.5, -25.0, -20.0, 25.5, 27.5)
    add_bounds(-32.5, 32.5, 20.0, 25.0, 25.5, 27.5)
    add_bounds(-32.5, 32.5, -25.0, -20.0, 20.5, 22.5)
    add_bounds(-32.5, 32.5, 20.0, 25.0, 20.5, 22.5)

with BuildPart() as lid_bp:
    add_bounds(-32.5, 32.5, -18.5, 18.5, 0.0, 2.0)
    add_bounds(-32.5, 32.5, -18.5, 18.5, 28.0, 30.0)
    add_bounds(38.0, 40.0, -18.5, 18.5, 2.8, 20.2)
    add_bounds(30.5, 40.0, -18.5, -16.5, 0.0, 2.0)
    add_bounds(30.5, 40.0, 16.5, 18.5, 0.0, 2.0)
    add_bounds(30.5, 40.0, -18.5, -16.5, 28.0, 30.0)
    add_bounds(30.5, 40.0, 16.5, 18.5, 28.0, 30.0)
    add_bounds(38.0, 40.0, -18.5, -16.5, 0.0, 30.0)
    add_bounds(38.0, 40.0, 16.5, 18.5, 0.0, 30.0)
    add_bounds(-37.6, 40.0, -22.6, -18.5, 23.0, 25.0)
    add_bounds(-37.6, 40.0, 18.5, 22.6, 23.0, 25.0)
    add_bounds(38.0, 40.0, -22.6, -16.5, 23.0, 25.0)
    add_bounds(38.0, 40.0, 16.5, 22.6, 23.0, 25.0)

result = {
    "box": box_bp.part.solids()[0],
    "lid": lid_bp.part.solids()[0],
}
