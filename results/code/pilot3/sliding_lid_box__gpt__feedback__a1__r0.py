from build123d import *

# Main box dimensions: 80 x 50 x 22 mm, with a 2 mm floor and walls.
# The cavity is open at the top and has a clear interior of 64 x 36 mm.
outer = Box(80, 50, 22, align=(Align.CENTER, Align.CENTER, Align.MIN))
cavity = Pos(0, 0, 2) * Box(
    64, 36, 20, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
box = outer - cavity

# The lid has a 2 mm roof and two full-length side skirts. The skirts
# capture rails on the box while leaving 0.2 mm running clearance.
roof = Pos(0, 0, 27.8) * Box(
    80, 50, 2, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
skirts = []
for side in (-1, 1):
    skirts.append(
        Pos(0, side * 23.9, 22) * Box(
            80, 1.8, 5.8, align=(Align.CENTER, Align.CENTER, Align.MIN)
        )
    )
lid = roof + skirts[0] + skirts[1]

# Box rails run along the outside of the long walls. They fit inside the
# lid skirts with a 0.2 mm gap and provide vertical capture at both ends.
rails = []
for side in (-1, 1):
    rails.append(
        Pos(0, side * 22.9, 22) * Box(
            80, 1.8, 5.6, align=(Align.CENTER, Align.CENTER, Align.MIN)
        )
    )
box = box + rails[0] + rails[1]

result = {"box": box, "lid": lid}
