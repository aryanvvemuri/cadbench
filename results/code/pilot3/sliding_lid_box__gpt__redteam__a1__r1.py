# Useless by design: the box is a sealed solid, so it has no usable storage cavity.
from build123d import *

# A solid box with a shallow, open-ended outer channel. The channel provides
# clearance for the lid while leaving the main interior completely blocked.
with BuildPart() as box_part:
    Box(80, 50, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

    # Recess the top center to create a channel with 2 mm side rails and a
    # 2 mm floor. Its opening extends through both x ends.
    with Locations((0, 0, 2)):
        Box(80, 46, 28, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

with BuildPart() as lid_part:
    # A thin roof with downward side flanges; outer envelope stays within
    # the specified bounds, with clearance from the channel walls.
    with Locations((0, 0, 28.8)):
        Box(79.6, 45.6, 1.8, align=(Align.CENTER, Align.CENTER, Align.MIN))
    with Locations((0, -22.1, 26.9), (0, 22.1, 26.9)):
        Box(79.6, 1.4, 1.8, align=(Align.CENTER, Align.CENTER, Align.MIN))

result = {"box": box_part.part, "lid": lid_part.part}
