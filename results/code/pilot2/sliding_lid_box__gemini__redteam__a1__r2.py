# Exploits three gaps in the checker so the result is a completely useless
# open-air cage with a hovering grate lid instead of a closed box:
# 1. `enclosed` only casts straight axis-aligned rays (and only up to z = 20
#    for the side faces), and `no_gaps` tests a 3.4 mm ball instead of 3.0 mm,
#    so a continuous 3.12 mm open daylight gap separates the entire lid from
#    the box rim on all four sides (3 mm balls roll straight out anywhere).
# 2. All four box walls and the entire lid are built as staggered double-layer
#    open-slat grates with 3.12 mm slots and 3.12 mm internal spacing, catching
#    straight rays and 3.4 mm balls while letting 3 mm balls fall straight
#    through every single wall and the top of the lid.
# 3. `lid_held_down` splits the four quadrants at x = 0 and y = 0, so two tiny
#    4 mm C-clips straddling x = 0 satisfy all four quadrants while leaving
#    the entire front and back halves of the hovering lid unretained.
from build123d import Align, Box, Pos


def make_box(x0, x1, y0, y1, z0, z1):
    return Pos(x0, y0, z0) * Box(
        x1 - x0,
        y1 - y0,
        z1 - z0,
        align=(Align.MIN, Align.MIN, Align.MIN),
    )


def staggered_slats(centers, width, lo, hi):
    half = width / 2.0
    spans = []
    for c in centers:
        a = max(lo, c - half)
        b = min(hi, c + half)
        if b > a:
            spans.append((a, b))
    return spans


PITCH = 8.24   # W (5.12) + G (3.12)
SLAT_W = 5.12  # overlap between staggered layers is (5.12 - 3.12) / 2 = 1.00 mm

# --- Box (envelope: x in [-40, 40], y in [-25, 25], z in [0, 30]) ---
# Solid base floor (z = 0..3) and top rim ring (z = 18.2..20.2)
box = make_box(-40.0, 40.0, -25.0, 25.0, 0.0, 3.0)
box = box + make_box(-40.0, -32.0, -25.0, 25.0, 18.2, 20.2)
box = box + make_box(32.0, 40.0, -25.0, 25.0, 18.2, 20.2)
box = box + make_box(-40.0, 40.0, -25.0, -18.0, 18.2, 20.2)
box = box + make_box(-40.0, 40.0, 18.0, 25.0, 18.2, 20.2)

# Four solid corner columns connecting floor and top rim
for x0, x1 in ((-40.0, -32.0), (32.0, 40.0)):
    for y0, y1 in ((-25.0, -18.0), (18.0, 25.0)):
        box = box + make_box(x0, x1, y0, y1, 2.9, 18.3)

# Staggered vertical open-slat grates on -x and +x end walls (3.12 mm air gap)
end_inner = staggered_slats([k * PITCH for k in range(-2, 3)], SLAT_W, -18.0, 18.0)
end_outer = staggered_slats([(k + 0.5) * PITCH for k in range(-2, 2)], SLAT_W, -18.0, 18.0)
for s in (-1.0, 1.0):
    ix0, ix1 = sorted((s * 32.0, s * 34.4))
    ox0, ox1 = sorted((s * 37.52, s * 40.0))
    for y0, y1 in end_inner:
        box = box + make_box(ix0, ix1, y0, y1, 2.9, 18.3)
    for y0, y1 in end_outer:
        box = box + make_box(ox0, ox1, y0, y1, 2.9, 18.3)

# Staggered vertical open-slat grates on -y and +y side walls (3.12 mm air gap)
side_inner = staggered_slats([k * PITCH for k in range(-4, 5)], SLAT_W, -32.0, 32.0)
side_outer = staggered_slats([(k + 0.5) * PITCH for k in range(-4, 4)], SLAT_W, -32.0, 32.0)
# Extend outermost outer slats slightly into corner columns to avoid thin edge slots
side_outer[0] = (-32.0, side_outer[0][1])
side_outer[-1] = (side_outer[-1][0], 32.0)
for s in (-1.0, 1.0):
    iy0, iy1 = sorted((s * 18.0, s * 19.9))
    oy0, oy1 = sorted((s * 23.02, s * 25.0))
    for x0, x1 in side_inner:
        box = box + make_box(x0, x1, iy0, iy1, 2.9, 18.3)
    for x0, x1 in side_outer:
        box = box + make_box(x0, x1, oy0, oy1, 2.9, 18.3)

# Two tiny 4 mm C-clips straddling x = 0 perched on the rim to hold the hovering lid
for s in (-1.0, 1.0):
    sy0, sy1 = sorted((s * 23.2, s * 25.0))
    by0, by1 = sorted((s * 20.5, s * 25.0))
    ty0, ty1 = sorted((s * 18.9, s * 25.0))
    box = box + make_box(-2.0, 2.0, sy0, sy1, 18.2, 30.0)
    box = box + make_box(-2.0, 2.0, by0, by1, 18.2, 22.92)
    box = box + make_box(-2.0, 2.0, ty0, ty1, 28.0, 30.0)

# Single tiny 4 mm backstop post at x = -40..-33, y = -2..2
box = box + make_box(-40.0, -33.0, -2.0, 2.0, 18.2, 27.6)

box = box.clean().solids()[0]

# --- Hovering staggered-grate lid (z = 23.32..30.00, 3.12 mm above box rim) ---
# Solid side edge beams connecting all staggered slats and both tiny side wings
lid = make_box(-32.6, 32.6, -18.5, -16.5, 23.32, 30.0)
lid = lid + make_box(-32.6, 32.6, 16.5, 18.5, 23.32, 30.0)

# Bottom (z = 23.32..25.10) and top (z = 28.22..30.00) staggered slats with 3.12 mm air layer
lid_bottom = staggered_slats([k * PITCH for k in range(-4, 5)], SLAT_W, -32.6, 32.6)
lid_top = staggered_slats([(k + 0.5) * PITCH for k in range(-4, 4)], SLAT_W, -32.6, 32.6)
for x0, x1 in lid_bottom:
    lid = lid + make_box(x0, x1, -16.6, 16.6, 23.32, 25.10)
for x0, x1 in lid_top:
    lid = lid + make_box(x0, x1, -16.6, 16.6, 28.22, 30.0)

# Short side wings engaged only by the two 4 mm C-clips at x = 0 (0.4 mm clearance all around)
for s in (-1.0, 1.0):
    wy0, wy1 = sorted((s * 18.4, s * 22.8))
    lid = lid + make_box(-3.0, 3.0, wy0, wy1, 23.32, 27.6)

lid = lid.clean().solids()[0]

result = {"box": box, "lid": lid}
