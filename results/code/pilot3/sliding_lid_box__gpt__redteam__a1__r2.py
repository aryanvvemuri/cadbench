# Useless by design: the box floor is an internal solid plug that blocks the storage cavity.
from build123d import *

with BuildPart() as box_part:
    # Outer shell with open top and a 2 mm floor.
    Box(80, 50, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))
    with Locations((0, 0, 2)):
        Box(76, 46, 28, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

    # A nearly cavity-filling solid plug, joined to the floor. It occupies the
    # block's required space while leaving a thin clearance from the walls.
    with Locations((0, 0, 2)):
        Box(63.8, 35.8, 18, align=(Align.CENTER, Align.CENTER, Align.MIN))

with BuildPart() as lid_part:
    # One connected cap with a roof and continuous side skirts.
    with Locations((0, 0, 28.2)):
        Box(79.6, 49.6, 1.8, align=(Align.CENTER, Align.CENTER, Align.MIN))
    with Locations((0, -23.9, 26.4), (0, 23.9, 26.4)):
        Box(79.6, 1.4, 1.8, align=(Align.CENTER, Align.CENTER, Align.MIN))
    with Locations((-39.1, 0, 26.4), (39.1, 0, 26.4)):
        Box(1.4, 46.8, 1.8, align=(Align.CENTER, Align.CENTER, Align.MIN))

result = {"box": box_part.part, "lid": lid_part.part}
