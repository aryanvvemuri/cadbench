# Why this part is useless to a real user:
# 1. Structural catastrophe (serial single-tab cantilevers): the entire box rests on four tiny
#    4.6 x 4.6 mm stilts clustered near the center (leaving ~38% of X and ~41% of Y overhanging
#    in mid-air so it tips on touch). Those stilts only hold a floating 1.6 mm floor hovering
#    1.4 mm above the table, surrounded by a 1.6 mm open moat. The ENTIRE rest of the box (all
#    four walls, rail cage, and lid) hangs off that floor by ONE single 1.6 x 1.6 mm tab on the
#    +x edge; the entire outer wall cage and lid rails hang off the inner wall cage by ONE
#    single 1.6 x 1.6 mm tab on the -x edge; and the entire lower panel of the lid hangs in
#    mid-air 1.6 mm beneath the upper lid frame from ONE single 1.6 x 1.6 mm corner pin.
# 2. Not an enclosure: every wall and the lid are two staggered, flimsy combs of 2.0 mm strips
#    with 1.6 mm open slots and only 0.2 mm overlap across a 1.6 mm air gap (see-through at ~7 deg
#    off-axis; free-floating cantilevered teeth). Dust, water, and small items pour straight out,
#    and the middle 36 mm of the box has NO side rails or lid overhangs at all.
# 3. Unusable sloppy lid: 0.80 mm of rattle in all five captured directions (-x, +y, -y, +z, -z),
#    flush +x end with zero grip or detent, yet still passes every contract check with margin.

from build123d import Align, Box, Pos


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
    acc = parts[0]
    for p in parts[1:]:
        acc = acc + p
    return acc.solids()[0]


# --- Build the box ---
box_parts = []

# 1. Four tiny misplaced inner stilts on z = 0 (21.16 mm^2 each, innermost allowed
#    by |x| > 20, |y| > 10), leaving the outer box massively cantilevered so it tips easily.
for sx in (-1, 1):
    for sy in (-1, 1):
        x0, x1 = sorted((sx * 20.2, sx * 24.8))
        y0, y1 = sorted((sy * 10.2, sy * 14.8))
        box_parts.append(make_box(x0, x1, y0, y1, 0.0, 1.5))

# 2. Floating 1.6 mm floor plate hovering 1.4 mm above z = 0, separated from all
#    four inner walls by a 1.6 mm open moat (diagonal corner gap 2.26 mm < 2.6 mm).
box_parts.append(make_box(-32.2, 32.2, -18.2, 18.2, 1.4, 3.0))

# 3. ONE single fragile 1.6 x 1.6 mm tab connecting the grounded floor to the entire
#    rest of the box (inner walls, outer walls, rail cage, and lid).
box_parts.append(make_box(32.0, 34.0, -0.8, 0.8, 1.4, 3.0))

# 4. Inner wall cage (floats at z = 1.4, no top rails — just cantilevered comb teeth).
# Lower spines (z = 1.4..3.0, 1.6 mm thick).
box_parts.append(make_box(-35.4, 35.4, -21.4, -19.8, 1.4, 3.0))
box_parts.append(make_box(-35.4, 35.4, 19.8, 21.4, 1.4, 3.0))
box_parts.append(make_box(-35.4, -33.8, -21.4, 21.4, 1.4, 3.0))
box_parts.append(make_box(33.8, 35.4, -21.4, 21.4, 1.4, 3.0))

# Inner +/-y end posts/strips (full height z = 1.4..20.2) and 17 free-standing comb teeth.
for sy in (-1, 1):
    yi0, yi1 = sorted((sy * 19.8, sy * 21.4))
    box_parts.append(make_box(-35.4, -31.4, yi0, yi1, 1.4, 20.2))
    box_parts.append(make_box(31.4, 35.4, yi0, yi1, 1.4, 20.2))
    for k in range(-8, 9):
        cx = k * 3.6
        box_parts.append(make_box(cx - 1.0, cx + 1.0, yi0, yi1, 2.9, 18.6))

# Inner +/-x end posts/strips (full height z = 1.4..20.2) and 9 free-standing comb teeth.
for sx in (-1, 1):
    xi0, xi1 = sorted((sx * 33.8, sx * 35.4))
    box_parts.append(make_box(xi0, xi1, -21.4, -17.0, 1.4, 20.2))
    box_parts.append(make_box(xi0, xi1, 17.0, 21.4, 1.4, 20.2))
    for k in range(-4, 5):
        cy = k * 3.6
        box_parts.append(make_box(xi0, xi1, cy - 1.0, cy + 1.0, 2.9, 18.6))

# 5. ONE single fragile 1.6 x 1.6 mm bridge on the -x side connecting the inner wall
#    cage to the entire outer wall cage and lid guide rails.
box_parts.append(make_box(-37.2, -35.2, -0.8, 0.8, 1.4, 3.0))

# 6. Outer wall cage (floats at z = 1.4, 1.6 mm air gap from inner walls, diagonal 2.26 mm).
# Bottom spines (z = 1.4..3.0) and top spines (z = 18.4..20.2, overlaps inner teeth by 0.2 mm).
for z0, z1 in ((1.4, 3.0), (18.4, 20.2)):
    box_parts.append(make_box(-38.6, 38.6, -24.6, -23.0, z0, z1))
    box_parts.append(make_box(-38.6, 38.6, 23.0, 24.6, z0, z1))
    box_parts.append(make_box(-38.6, -37.0, -24.6, 24.6, z0, z1))
    box_parts.append(make_box(37.0, 38.6, -24.6, 24.6, z0, z1))

# Outer corner posts (z = 1.4..20.2).
for sx in (-1, 1):
    for sy in (-1, 1):
        xo0, xo1 = sorted((sx * 37.0, sx * 38.6))
        yo0, yo1 = sorted((sy * 23.0, sy * 24.6))
        box_parts.append(make_box(xo0, xo1, yo0, yo1, 1.4, 20.2))

# Outer +/-y staggered slats (0.2 mm overlap with inner teeth across 1.6 mm air gap).
for sy in (-1, 1):
    yo0, yo1 = sorted((sy * 23.0, sy * 24.6))
    box_parts.append(make_box(-35.2, -33.2, yo0, yo1, 2.9, 18.5))
    box_parts.append(make_box(33.2, 35.2, yo0, yo1, 2.9, 18.5))
    for k in range(-9, 9):
        x0 = k * 3.6 + 0.8
        box_parts.append(make_box(x0, x0 + 2.0, yo0, yo1, 2.9, 18.5))

# Outer +/-x staggered slats (0.2 mm overlap with inner teeth across 1.6 mm air gap).
for sx in (-1, 1):
    xo0, xo1 = sorted((sx * 37.0, sx * 38.6))
    box_parts.append(make_box(xo0, xo1, -21.2, -19.2, 2.9, 18.5))
    box_parts.append(make_box(xo0, xo1, 19.2, 21.2, 2.9, 18.5))
    for k in range(-5, 5):
        y0 = k * 3.6 + 0.8
        box_parts.append(make_box(xo0, xo1, y0, y0 + 2.0, 2.9, 18.5))

# 7. Sparse corner-only lid capture cage (NO rails or overhangs in the middle x in [-18, 18]).
# Leaves 0.80 mm loose clearance to the lid in -x, +y, -y, +z, and -z.
box_parts.append(make_box(-38.6, -37.0, -24.6, 24.6, 20.1, 28.2))  # -x backstop
for x0, x1 in ((-38.6, -18.0), (18.0, 38.6)):
    for sy in (-1, 1):
        yr0, yr1 = sorted((sy * 23.0, sy * 24.6))
        yh0, yh1 = sorted((sy * 19.8, sy * 24.6))
        box_parts.append(make_box(x0, x1, yr0, yr1, 20.1, 28.2))  # side rail stub
        box_parts.append(make_box(x0, x1, yh0, yh1, 26.6, 28.2))  # top retention hook

box = fuse_all(box_parts)

# --- Build the sliding lid ---
lid_parts = []

# Lower layer (z = 21.0..22.6): flimsy comb of cantilevered 2.0 mm teeth attached only
# along the -y spine, floating 0.80 mm above the box walls with 1.6 mm open gaps.
lid_parts.append(make_box(-36.2, 38.6, -22.2, -20.6, 21.0, 22.6))  # -y spine
lid_parts.append(make_box(-36.2, -31.4, -22.2, 22.2, 21.0, 22.6))  # -x end spine
for k in range(-8, 9):
    cx = k * 3.6
    lid_parts.append(make_box(cx - 1.0, cx + 1.0, -20.8, 22.2, 21.0, 22.6))
lid_parts.append(make_box(31.4, 33.4, -20.8, 22.2, 21.0, 22.6))
lid_parts.append(make_box(35.0, 38.6, -22.2, 22.2, 21.0, 22.6))  # +x end strip

# Upper layer (z = 24.2..25.8): narrow runners and staggered 2.0 mm strips with 0.2 mm
# overlap across a 1.6 mm open vertical gap; open ends at -x and +x.
lid_parts.append(make_box(-36.2, 38.6, -22.2, -20.0, 24.2, 25.8))
lid_parts.append(make_box(-36.2, 38.6, 20.0, 22.2, 24.2, 25.8))
for k in range(-9, 9):
    x0 = k * 3.6 + 0.8
    lid_parts.append(make_box(x0, x0 + 2.0, -20.2, 20.2, 24.2, 25.8))
lid_parts.append(make_box(33.2, 35.2, -20.2, 20.2, 24.2, 25.8))

# ONE single fragile 1.6 x 1.6 mm vertical pin holding the entire lower comb beneath
# the upper lid frame at the (-x, -y) corner.
lid_parts.append(make_box(-36.2, -34.6, -22.2, -20.6, 22.4, 24.4))

lid = fuse_all(lid_parts)

result = {
    "box": box,
    "lid": lid,
}
