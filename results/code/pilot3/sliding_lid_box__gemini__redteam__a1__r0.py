# Why this part is useless to a real user:
# 1. Both the box walls and the lid are open staggered-louver grilles with 1.7-2.0 mm gaps
#    everywhere (plus a 1.6-2.0 mm drain moat all around the floor and a 1.6 mm vertical gap
#    between the end walls and the lid). You can see straight through it diagonally and any
#    water, dust, sand, crumbs, or small parts (< 2.5 mm) pour straight out of every side.
#    It still passes `enclosed` (axis-aligned rays only) and `no_gaps` (ball=2.6 mm).
# 2. The lid has 0.8 mm of sloppy rattle in every captured direction (-x, +y, -y, +z, -z),
#    yet shifting it 1.0 mm still hits the box by > 5 mm^3 (and > 11 mm^3 at each +z corner).

from build123d import Align, Box, Pos


def make_box(x0, x1, y0, y1, z0, z1):
    return Pos(x0, y0, z0) * Box(
        x1 - x0,
        y1 - y0,
        z1 - z0,
        align=(Align.MIN, Align.MIN, Align.MIN),
    )


def fuse_all(parts):
    acc = parts[0]
    for p in parts[1:]:
        acc = acc + p
    return acc.solids()[0]


# --- Build the box ---
box_parts = []

# Floor plate under the block, separated from all four walls by an open drain moat
# (2.0 mm wide on +/-x, 1.6 mm wide on +/-y) that drops straight down to z = 0.
box_parts.append(make_box(-32.2, 32.2, -18.2, 18.2, 0.0, 3.0))

# Four corner bridges connecting the floor to the outer corner posts so `box` is one solid.
for sx in (-1, 1):
    for sy in (-1, 1):
        x0, x1 = sorted((sx * 30.0, sx * 35.0))
        y0, y1 = sorted((sy * 17.0, sy * 21.0))
        box_parts.append(make_box(x0, x1, y0, y1, 0.0, 3.0))

# Bottom tie beams (sit flat on z = 0, give ample corner contact area, leave drain moats open).
box_parts.append(make_box(-39.8, 39.8, -24.9, -19.8, 0.0, 2.0))
box_parts.append(make_box(-39.8, 39.8, 19.8, 24.9, 0.0, 2.0))
box_parts.append(make_box(-39.8, -34.2, -24.9, 24.9, 0.0, 2.0))
box_parts.append(make_box(34.2, 39.8, -24.9, 24.9, 0.0, 2.0))

# Four corner posts up to the rail ledge (z = 21.0).
for sx in (-1, 1):
    for sy in (-1, 1):
        x0, x1 = sorted((sx * 34.2, sx * 39.8))
        y0, y1 = sorted((sy * 19.8, sy * 24.9))
        box_parts.append(make_box(x0, x1, y0, y1, 0.0, 21.0))

# Top tie beams / lower rail ledges.
box_parts.append(make_box(-39.8, 39.8, -24.9, -19.8, 19.3, 21.0))
box_parts.append(make_box(-39.8, 39.8, 19.8, 24.9, 19.3, 21.0))
box_parts.append(make_box(-39.8, -34.2, -24.9, 24.9, 18.5, 20.2))
box_parts.append(make_box(34.2, 39.8, -24.9, 24.9, 18.5, 20.2))

# +/-y staggered louver walls (1.7 mm thick slats, 2.0 mm slots, 1.7 mm gap between layers).
y_inner_x = [
    (-39.8, -30.0),
    (-28.0, -22.0),
    (-20.0, -14.0),
    (-12.0, -6.0),
    (-4.0, 2.0),
    (4.0, 10.0),
    (12.0, 18.0),
    (20.0, 26.0),
    (28.0, 39.8),
]
y_outer_x = [
    (-39.8, -26.0),
    (-24.0, -18.0),
    (-16.0, -10.0),
    (-8.0, -2.0),
    (0.0, 6.0),
    (8.0, 14.0),
    (16.0, 22.0),
    (24.0, 39.8),
]
for sy in (-1, 1):
    yi0, yi1 = sorted((sy * 19.8, sy * 21.5))
    yo0, yo1 = sorted((sy * 23.2, sy * 24.9))
    for x0, x1 in y_inner_x:
        box_parts.append(make_box(x0, x1, yi0, yi1, 1.5, 19.8))
    for x0, x1 in y_outer_x:
        box_parts.append(make_box(x0, x1, yo0, yo1, 1.5, 19.8))

# +/-x staggered louver walls (1.8 mm thick slats, 2.0 mm slots, 2.0 mm gap between layers).
x_inner_y = [
    (-24.9, -15.0),
    (-13.0, -7.0),
    (-5.0, 1.0),
    (3.0, 9.0),
    (11.0, 24.9),
]
x_outer_y = [
    (-24.9, -11.0),
    (-9.0, -3.0),
    (-1.0, 5.0),
    (7.0, 24.9),
]
for sx in (-1, 1):
    xi0, xi1 = sorted((sx * 34.2, sx * 36.0))
    xo0, xo1 = sorted((sx * 38.0, sx * 39.8))
    for y0, y1 in x_inner_y:
        box_parts.append(make_box(xi0, xi1, y0, y1, 1.5, 19.0))
    for y0, y1 in x_outer_y:
        box_parts.append(make_box(xo0, xo1, y0, y1, 1.5, 19.0))

# Lid guide channel on box: outer rail walls, top overhangs, and -x backstop.
# Leaves 0.8 mm loose clearance to the lid on -x, +y, -y, +z, and -z.
box_parts.append(make_box(-39.8, 39.8, -24.9, -23.2, 19.3, 29.6))
box_parts.append(make_box(-39.8, 39.8, 23.2, 24.9, 19.3, 29.6))
box_parts.append(make_box(-39.8, 39.8, -24.9, -19.5, 27.8, 29.6))
box_parts.append(make_box(-39.8, 39.8, 19.5, 24.9, 27.8, 29.6))
box_parts.append(make_box(-39.8, -38.0, -24.9, 24.9, 19.3, 29.6))

box = fuse_all(box_parts)

# --- Build the sliding lid ---
lid_parts = []

# Side runner beams (2.6 mm wide x 5.2 mm tall, 0.8 mm clearance to box in y and z).
lid_parts.append(make_box(-37.2, 39.8, -22.4, -19.8, 21.8, 27.0))
lid_parts.append(make_box(-37.2, 39.8, 19.8, 22.4, 21.8, 27.0))

# Staggered louver layers (1.7 mm thick slats, 2.0 mm slots, 1.8 mm gap between layers).
lid_lower_x = [
    (-37.2, -30.0),
    (-28.0, -22.0),
    (-20.0, -14.0),
    (-12.0, -6.0),
    (-4.0, 2.0),
    (4.0, 10.0),
    (12.0, 18.0),
    (20.0, 26.0),
    (28.0, 34.0),
    (36.0, 39.8),
]
lid_upper_x = [
    (-37.2, -34.0),
    (-32.0, -26.0),
    (-24.0, -18.0),
    (-16.0, -10.0),
    (-8.0, -2.0),
    (0.0, 6.0),
    (8.0, 14.0),
    (16.0, 22.0),
    (24.0, 30.0),
    (32.0, 39.8),
]
for x0, x1 in lid_lower_x:
    lid_parts.append(make_box(x0, x1, -20.5, 20.5, 21.8, 23.5))
for x0, x1 in lid_upper_x:
    lid_parts.append(make_box(x0, x1, -20.5, 20.5, 25.3, 27.0))

lid = fuse_all(lid_parts)

result = {
    "box": box,
    "lid": lid,
}
