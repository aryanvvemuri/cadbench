from build123d import *

# Box shell: 1.5 mm side walls and floor, with a 1.5 mm rim.
box_outer = Box(80, 50, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))
box_void = Pos(0, 0, 1.5) * Box(
    77, 47, 28.5, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
box = box_outer - box_void

# A lid with a flat roof and four downward skirts. It encloses the cavity and
# reaches around the box walls with 0.2 mm clearance.
lid_outer = Pos(0, 0, 28.7) * Box(
    80, 50, 1.3, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
lid_outer += Pos(0, 0, 24.5) * Box(
    80, 50, 4.2, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
lid_inner = Pos(0, 0, 24.4) * Box(
    79.6, 49.6, 5, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
lid = lid_outer - lid_inner

result = {"box": box, "lid": lid}
