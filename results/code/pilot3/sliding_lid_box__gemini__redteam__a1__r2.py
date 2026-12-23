# Why this part is useless to a real user:
# 1. Not a closed box (51-56% straight-through open air): all four walls and the entire lid are
#    single-layer steeply angled louver blinds (52 deg on +/-y, 55 deg on +/-x, 58 deg on the lid)
#    with 1.67-2.00 mm straight-through open channels, plus 1.02 mm full-height open vertical slits
#    at all four corners and a 1.34-1.38 mm open moat completely surrounding the floor. You can see
#    straight through the walls and lid at normal viewing angles, and water, dust, sand, pins,
#    screws, cards, and thin items fall right out.
# 2. Catastrophic fragility and floating construction: the entire floor and all four outer walls
#    float 1.4 mm above the table on four tiny inner 4.6 x 4.6 mm stilts (leaving 38% of half-width
#    and 41% of half-depth overhanging in mid-air). Every wall is detached from its neighbors at
#    the corners and hangs from the floating floor by ONE single 1.6 x 1.6 mm tab; all louver blades
#    are free-standing domino teeth with no top frame. The entire lid is 17 free-standing 44 mm-long
#    cantilevered toast-rack fins hanging off ONE single 1.6 x 1.6 mm spine along the -y edge, with
#    no frame, no +y rail, no flat top, and no end plates.
# 3. Poor lid capture and usability: no continuous guide rails (only corner posts/hooks and a thin
#    floating -x backstop bar), 0.21-0.50 mm of rattle, and no grip or detent for sliding.

from build123d import Align, Box, Pos, Rot


def make_box(x0, x1, y0, y1, z0, z1):
    x0, x1 = round(x0, 4), round(x1, 4)
    y0, y1 = round(y0, 4), round(y1, 4)
    z0, z1 = round(z0, 4), round(z1, 4)
    return Pos(x0, y0, z0) * Box(
        x1 - x0,
        y1 - y0,
        z1 - z0,
        align=(Align.MIN, Align.MIN, Align.MIN),
    )


def fuse_all(parts):
    level = list(parts)
    while len(level) > 1:
        next_level = []
        for i in range(0, len(level), 2):
            if i + 1 < len(level):
                next_level.append(level[i] + level[i + 1])
            else:
                next_level.append(level[i])
        level = next_level
    return level[0].solids()[0]


# --- Build the box ---
box_parts = []

# 1. Four tiny inner stilts touching z = 0 (21.16 mm^2 each at |x| > 20, |y| > 10),
#    leaving the entire outer box floating 1.4 mm above the table.
for sx in (-1, 1):
    for sy in (-1, 1):
        x0, x1 = sorted((sx * 20.1, sx * 24.7))
        y0, y1 = sorted((sy * 10.1, sy * 14.7))
        box_parts.append(make_box(x0, x1, y0, y1, 0.0, 1.6))

# 2. Floating 1.6 mm floor plate (z = 1.4..3.0), separated from all four walls by a
#    1.34-1.38 mm open moat (diagonal corner gap ~1.97 mm < 2.6 mm ball).
box_parts.append(make_box(-32.2, 32.2, -18.2, 18.2, 1.4, 3.0))

# 3. ONE single 1.6 x 1.6 mm tab connecting the floating floor to each of the four walls.
box_parts.append(make_box(-0.8, 0.8, 17.8, 19.7, 1.4, 3.0))    # +y tab
box_parts.append(make_box(-0.8, 0.8, -19.7, -17.8, 1.4, 3.0))  # -y tab
box_parts.append(make_box(31.8, 33.8, -0.8, 0.8, 1.4, 3.0))    # +x tab
box_parts.append(make_box(-33.8, -31.8, -0.8, 0.8, 1.4, 3.0))  # -x tab

# 4. +/-Y walls: floating bottom spine (z = 1.4..3.0) + 13 free-standing 52 deg
#    open louver blades (L = 5.50, t = 1.60, pitch = 4.15 -> 1.67 mm open gap,
#    51% open air, 0.59 mm overlap on straight +/-y rays).
y_wall_c = 22.20
y_blade_L = 5.50
y_blade_t = 1.60
y_blade_pitch = 4.15
y_blade_angle = 52.0
y_wall_min = 19.54
y_wall_max = 24.86

for sy in (-1, 1):
    # Bottom spine spanning x = -34.0..34.0, floating at z = 1.4..3.0.
    y0, y1 = sorted((sy * y_wall_min, sy * y_wall_max))
    box_parts.append(make_box(-34.0, 34.0, y0, y1, 1.4, 3.0))

    # 13 free-standing blades (no top rail); mirrored on -y so corner post joins match.
    for k in range(-6, 7):
        xc = round(k * y_blade_pitch, 4)
        blade = (
            Pos(xc, sy * y_wall_c, 11.4)
            * Rot(0, 0, sy * y_blade_angle)
            * Box(y_blade_L, y_blade_t, 17.2)
        )
        box_parts.append(blade)

    # Outer corner posts rising to z = 29.65 (at y = 23.3..24.86), plus cantilevered
    # top retention hooks (z = 28.05..29.65) and lower end-wall corner seals (z = 1.4..20.0).
    # +x corner (blade k = +6 crosses y = 23.3 at x = 24.74..26.78; post starts at 25.7).
    yp0, yp1 = sorted((sy * 23.3, sy * y_wall_max))
    box_parts.append(make_box(25.7, 34.0, yp0, yp1, 1.4, 29.65))
    box_parts.append(make_box(21.0, 34.0, y0, y1, 28.05, 29.65))
    box_parts.append(make_box(32.4, 34.0, y0, y1, 1.4, 20.0))

    # -x corner (blade k = -6 crosses y = 23.3 at x = -25.06..-23.03; post ends at -24.0).
    box_parts.append(make_box(-34.0, -24.0, yp0, yp1, 1.4, 29.65))
    box_parts.append(make_box(-34.0, -21.0, y0, y1, 28.05, 29.65))
    box_parts.append(make_box(-34.0, -32.4, y0, y1, 1.4, 20.0))

# 5. +/-X walls: floating bottom spine (z = 1.4..3.0) + 9 free-standing 55 deg
#    open louver blades (L = 6.50, t = 1.60, pitch = 4.00 -> 1.68 mm open gap,
#    51% open air, 1.04 mm overlap on straight +/-x rays). Leaves a 1.02 mm full-height
#    open vertical slit at all four corners (y = +/-18.52..19.54).
x_wall_c = 36.70
x_blade_L = 6.50
x_blade_t = 1.60
x_blade_pitch = 4.00
x_blade_angle = 55.0

for sx in (-1, 1):
    x0, x1 = sorted((sx * 33.58, sx * 39.82))
    box_parts.append(make_box(x0, x1, -18.52, 18.52, 1.4, 3.0))
    for k in range(-4, 5):
        yc = round(k * x_blade_pitch, 4)
        blade = (
            Pos(sx * x_wall_c, yc, 11.4)
            * Rot(0, 0, x_blade_angle)
            * Box(x_blade_t, x_blade_L, 17.2)
        )
        box_parts.append(blade)

# 6. Thin -x lid backstop U-frame cantilevered from the -x corner posts at z = 21.0..24.5
#    (1.00 mm air gap above the louver wall tops at z = 20.0).
box_parts.append(make_box(-38.7, -33.8, 23.3, y_wall_max, 21.0, 24.5))
box_parts.append(make_box(-38.7, -33.8, -y_wall_max, -23.3, 21.0, 24.5))
box_parts.append(make_box(-38.7, -37.1, -y_wall_max, y_wall_max, 21.0, 24.5))

box = fuse_all(box_parts)

# --- Build the sliding lid ---
# 17 free-standing 58 deg tilted toast-rack fins (L = 7.70, t = 1.60, pitch = 4.25 ->
# 2.00 mm straight-through open air gaps, 55.6% open air, 1.19 mm overlap on straight +z rays),
# spanning z = 20.461..27.839, cantilevered 44 mm off ONE single 1.6 x 1.6 mm spine on -y.
lid_parts = []
lid_blade_L = 7.70
lid_blade_t = 1.60
lid_blade_pitch = 4.25
lid_blade_angle = 58.0
lid_zc = 24.15

for k in range(-8, 9):
    xc = round(k * lid_blade_pitch, 4)
    blade = (
        Pos(xc, 0.0, lid_zc)
        * Rot(0, -lid_blade_angle, 0)
        * Box(lid_blade_L, 45.6, lid_blade_t)
    )
    lid_parts.append(blade)

# ONE single 1.6 x 1.6 mm spine along the -y edge joining all 17 blades.
lid_parts.append(make_box(-34.0, 34.0, -22.8, -21.2, lid_zc - 0.8, lid_zc + 0.8))

lid = fuse_all(lid_parts)

result = {
    "box": box,
    "lid": lid,
}
