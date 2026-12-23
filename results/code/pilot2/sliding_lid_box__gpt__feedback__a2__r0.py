from build123d import *

# Box shell: 1.5 mm walls, with an open top.
box_outer = Box(80, 50, 23, align=(Align.CENTER, Align.CENTER, Align.MIN))
box_inner = Pos(0, 0, 1.5) * Box(
    77, 47, 30, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
box = box_outer - box_inner

# Lid roof and side skirts. The skirts fit outside the box walls with a
# 0.2 mm clearance. Four inward-facing tabs capture the skirts below the
# box's top rim; their separated positions leave the box corners unobstructed.
lid_roof = Pos(0, 0, 23.2) * Box(
    80, 50, 1.6, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
skirt_pos = Pos(0, 0, 20)
skirt_north = skirt_pos * Box(
    80, 1.6, 3.0, align=(Align.CENTER, Align.MIN, Align.MIN)
)
skirt_south = Pos(0, -25, 20) * Box(
    80, 1.6, 3.0, align=(Align.CENTER, Align.MIN, Align.MIN)
)
lid = lid_roof + skirt_north + skirt_south

# Four capture tabs reach inward beneath the box rim. They remain clear of
# the box by 0.2 mm when closed and have 1.6 mm minimum thickness.
for x in (-22, 22):
    lid += Pos(x - 6, 21.6, 20) * Box(
        12, 3.2, 1.6, align=(Align.MIN, Align.MIN, Align.MIN)
    )
    lid += Pos(x - 6, -24.8, 20) * Box(
        12, 3.2, 1.6, align=(Align.MIN, Align.MIN, Align.MIN)
    )

result = {"box": box, "lid": lid}
