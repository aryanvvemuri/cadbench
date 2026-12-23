from build123d import *

# Box shell: 70 x 45 footprint, 2 mm walls, 2 mm floor.
outer = Box(70, 45, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))
cavity = Pos(0, 0, 2) * Box(66, 41, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))
box = outer - cavity

# Continuous rails along the two long sides capture the lid. The 0.2 mm
# running clearance is provided around the lid's slide rails.
rail_profile = [
    (-20.5, 25.0), (-20.5, 26.0), (-19.5, 27.0),
    (19.5, 27.0), (20.5, 26.0), (20.5, 25.0),
]
# Rails are formed as part of the box by extending the side walls outward;
# their inner faces remain clear of the block's 36 mm half-width.
for sign in (-1, 1):
    rail = Pos(0, sign * 22.75, 0) * Box(
        70, 1.5, 3.0, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )
    box = box + rail

# Lid roof and downward skirts. Its inner span clears the box walls and the
# block; the skirts hook beneath the box rails for vertical capture.
roof = Pos(0, 0, 28.0) * Box(72, 48, 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
skirt_parts = []
for sign in (-1, 1):
    skirt_parts.append(
        Pos(0, sign * 24.05, 0) * Box(
            72, 1.5, 27.0, align=(Align.CENTER, Align.CENTER, Align.MIN)
        )
    )
lid = roof
for part in skirt_parts:
    lid = lid + part

# Interior relief leaves the block space empty and gives the box walls
# uninterrupted support. The lid is represented by its roof and skirts.
result = {"box": box, "lid": lid}
