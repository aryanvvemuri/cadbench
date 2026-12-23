from build123d import *

# Open box: 3 mm floor, 2 mm walls, and 2 mm high end rails.
box_outer = Box(72, 44, 22, align=(Align.CENTER, Align.CENTER, Align.MIN))
box_inner = Pos(0, 0, 3) * Box(68, 40, 19, align=(Align.CENTER, Align.CENTER, Align.MIN))
end_rails = (
    Pos(-35, 0, 22) * Box(2, 44, 3, align=(Align.CENTER, Align.CENTER, Align.MIN))
    + Pos(35, 0, 22) * Box(2, 44, 3, align=(Align.CENTER, Align.CENTER, Align.MIN))
)
box = (box_outer - box_inner) + end_rails

# The lid's side skirts run just outside the box walls. Inward lower hooks
# engage the box rails; the 0.2 mm clearances avoid contact when closed.
roof = Pos(0, 0, 27.8) * Box(80, 50, 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
skirts = (
    Pos(0, 24.1, 22.2) * Box(80, 1.8, 5.6, align=(Align.CENTER, Align.CENTER, Align.MIN))
    + Pos(0, -24.1, 22.2) * Box(80, 1.8, 5.6, align=(Align.CENTER, Align.CENTER, Align.MIN))
)
hooks = (
    Pos(0, 22.9, 22.2) * Box(80, 1.0, 1.8, align=(Align.CENTER, Align.CENTER, Align.MIN))
    + Pos(0, -22.9, 22.2) * Box(80, 1.0, 1.8, align=(Align.CENTER, Align.CENTER, Align.MIN))
)
lid = roof + skirts + hooks

result = {"box": box, "lid": lid}
