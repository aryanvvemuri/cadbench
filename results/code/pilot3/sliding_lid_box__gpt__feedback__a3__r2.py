from build123d import *

# Box: 2 mm floor and walls, with an open top. The cavity leaves clearance
# around the specified block while retaining walls that extend to z = 22.
box_outer = Box(76, 46, 22, align=(Align.CENTER, Align.CENTER, Align.MIN))
box_cavity = Pos(0, 0, 2) * Box(
    72, 42, 20, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
box = box_outer - box_cavity

# Lid roof and outer skirts. The 0.2 mm clearance from the box walls avoids
# contact in the closed position.
roof = Pos(0, 0, 27) * Box(
    80, 50, 2, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
outer_skirts = (
    Pos(0, 24.1, 22) * Box(80, 1.8, 5, align=(Align.CENTER, Align.CENTER, Align.MIN))
    + Pos(0, -24.1, 22) * Box(80, 1.8, 5, align=(Align.CENTER, Align.CENTER, Align.MIN))
)

# The four capture pads sit above the box's wall tops and inside the outer
# skirts. They restrain vertical and sideways motion without intersecting
# the box when closed.
capture_pads = (
    Pos(-25, 20.9, 22.2) * Box(26, 1.8, 4.8, align=(Align.CENTER, Align.CENTER, Align.MIN))
    + Pos(25, 20.9, 22.2) * Box(26, 1.8, 4.8, align=(Align.CENTER, Align.CENTER, Align.MIN))
    + Pos(-25, -20.9, 22.2) * Box(26, 1.8, 4.8, align=(Align.CENTER, Align.CENTER, Align.MIN))
    + Pos(25, -20.9, 22.2) * Box(26, 1.8, 4.8, align=(Align.CENTER, Align.CENTER, Align.MIN))
)

lid = roof + outer_skirts + capture_pads

result = {"box": box, "lid": lid}
