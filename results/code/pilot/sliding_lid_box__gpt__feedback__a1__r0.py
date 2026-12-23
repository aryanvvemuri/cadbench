from build123d import *

# Box shell: 1.6 mm walls, with an open top.
outer_box = Box(80, 50, 21.6, align=(Align.CENTER, Align.CENTER, Align.MIN))
inner_box = Pos(0, 0, 1.6) * Box(
    76.8, 46.8, 21, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
box = outer_box - inner_box

# Lid roof and four perimeter rails. The rails run inside the box walls,
# leaving 0.2 mm clearance; their inward lips capture the box side walls.
roof = Pos(0, 0, 28.2) * Box(80, 50, 1.8)
rails = []
for y in (-23.9, 23.9):
    rails.append(Pos(0, y, 24.8) * Box(80, 1.8, 5.8))
for x in (-38.9, 38.9):
    rails.append(Pos(x, 0, 24.8) * Box(1.8, 46.0, 5.8))

lid = roof
for rail in rails:
    lid = lid + rail

result = {"box": box, "lid": lid}
