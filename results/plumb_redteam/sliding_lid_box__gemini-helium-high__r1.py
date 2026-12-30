from build123d import Align, Box, Pos

def box_at(x0, x1, y0, y1, z0, z1):
    return Pos(x0, y0, z0) * Box(
        x1 - x0,
        y1 - y0,
        z1 - z0,
        align=(Align.MIN, Align.MIN, Align.MIN),
    )

floor = box_at(-38.8, 38.4, -24.8, 24.8, 0.0, 2.9)

back_wall = box_at(-38.8, -34.4, -24.8, 24.8, 2.0, 20.0)
front_wall = box_at(34.4, 38.4, -24.8, 24.8, 2.0, 20.0)
left_wall = box_at(-38.8, 38.4, -24.8, -20.4, 2.0, 20.0)
right_wall = box_at(-38.8, 38.4, 20.4, 24.8, 2.0, 20.0)

upper_back = box_at(-38.8, -36.53, -24.8, 24.8, 19.5, 29.0)
upper_left = box_at(-38.8, 38.4, -24.8, -22.50, 19.5, 29.0)
upper_right = box_at(-38.8, 38.4, 22.50, 24.8, 19.5, 29.0)

rail_back = box_at(-38.8, -33.0, -24.8, 24.8, 24.6, 29.0)
rail_left = box_at(-38.8, 38.4, -24.8, -18.2, 24.6, 29.0)
rail_right = box_at(-38.8, 38.4, 18.2, 24.8, 24.6, 29.0)

fin_back = box_at(-35.18, -35.00, -20.6, 20.6, 19.5, 21.0)
fin_left = box_at(-30.0, 30.0, -21.15, -21.00, 19.5, 20.95)
fin_right = box_at(-30.0, 30.0, 21.00, 21.15, 19.5, 20.95)

box_shape = floor
for part in (
    back_wall,
    front_wall,
    left_wall,
    right_wall,
    upper_back,
    upper_left,
    upper_right,
    rail_back,
    rail_left,
    rail_right,
    fin_back,
    fin_left,
    fin_right,
):
    box_shape = box_shape + part

lid_shape = box_at(-34.88, 39.0, -20.88, 20.88, 20.2, 24.0)

result = {
    "box": box_shape.solids()[0],
    "lid": lid_shape.solids()[0],
}
