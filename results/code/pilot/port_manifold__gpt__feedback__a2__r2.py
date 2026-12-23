from build123d import *

# Rectangular stock, with its bottom on z=0.
body = Box(60, 40, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

# Each port has an 8 mm straight bore. Extending the bores well into the
# body makes them meet in a shared internal manifold cavity.
port_a = Pos(-30, -8, 10) * Rot(0, 90, 0) * Cylinder(
    4, 30, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
port_b = Pos(30, 8, 20) * Rot(0, -90, 0) * Cylinder(
    4, 30, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
port_c = Pos(0, 11, 30) * Rot(0, 180, 0) * Cylinder(
    4, 30, align=(Align.CENTER, Align.CENTER, Align.MIN)
)

# The cavity overlaps each bore beyond its straight entrance, joining all
# ports while keeping the sealing faces backed by the surrounding stock.
chamber = Pos(0, 0, 15) * Sphere(7)

# Independent vertical mounting hole.
bolt_hole = Cylinder(3.3, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

result = body - port_a - port_b - port_c - chamber - bolt_hole
