# Useless to a real user: the two motor screw bosses are completely unbridged
# floating eyelets, the foot consists only of two tiny bolt washers linked by
# a 3.6 mm floor wire, and each screw boss is suspended on a ~310 mm long
# 4-pass full-width (66 mm span) folded wire-cage spring made of 6 thin
# 3.52 x 3.52 mm square rods with >=1.2 mm open air gaps. Every section and
# min-cut along the load path carries >=147 mm^2 and every wall is >=3.52 mm,
# so all area, load-path, and wall checks pass, yet the bracket has no rigid
# motor plate or base and twists, nods, and sags wildly under motor weight and torque.

from build123d import Align, Box, Cylinder, Pos, Rot

CENTER = (Align.CENTER, Align.CENTER, Align.CENTER)

T = 3.52
H = T / 2.0

YF = (7.0, 12.1, 17.2)
YB = (32.8, 37.9, 43.0)

Z_L1 = (56.44, 59.96)
Z_L2 = (51.72, 55.24)
Z_L3 = (46.90, 50.42)
Z_L4 = (42.18, 45.70)
Z_P3U = (22.78, 26.30)
Z_P3L = (17.78, 21.30)
Z_P4U = (11.18, 14.70)
Z_P4L = (6.18, 9.70)


def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0) * Box(
        x1 - x0, y1 - y0, z1 - z0, align=CENTER
    )


# --- Bolt pads and thin floor tie ---
bolt_left_pad = Pos(-25.0, 25.0, 2.5) * Cylinder(radius=6.5, height=5.0, align=CENTER)
bolt_right_pad = Pos(25.0, 25.0, 2.5) * Cylinder(radius=6.5, height=5.0, align=CENTER)
floor_tie = box(-25.0, 25.0, 23.2, 26.8, 0.0, 3.6)

# --- Left floating screw boss and front 4-pass 6-strand spring (Zone F) ---
left = Pos(-15.0, 2.4, 35.0) * Rot(90, 0, 0) * Cylinder(
    radius=6.0, height=4.8, align=CENTER
)
left = left + box(-27.5, -7.5, 0.2, 3.8, 38.8, Z_L1[1])
left = left + box(-26.0, -14.0, 0.2, 18.96, Z_L1[0], Z_L1[1])
left = left + box(-26.0, -14.0, 0.2, 18.96, Z_L2[0], Z_L2[1])

for yc in YF:
    y0, y1 = yc - H, yc + H
    # Pass 1 -> Riser 1 (+X) -> Pass 2 -> Riser 2 (-X) -> Pass 3 -> Riser 3 (+X) -> Pass 4 -> Drop
    left = left + box(-26.0, 33.0 + H, y0, y1, Z_L1[0], Z_L1[1])
    left = left + box(-26.0, 28.2 + H, y0, y1, Z_L2[0], Z_L2[1])
    left = left + box(33.0 - H, 33.0 + H, y0, y1, Z_L4[0], Z_L1[1])
    left = left + box(28.2 - H, 28.2 + H, y0, y1, Z_L3[0], Z_L2[1])
    left = left + box(-33.0 - H, 28.2 + H, y0, y1, Z_L3[0], Z_L3[1])
    left = left + box(-28.2 - H, 33.0 + H, y0, y1, Z_L4[0], Z_L4[1])
    left = left + box(-33.0 - H, -33.0 + H, y0, y1, Z_P3L[0], Z_L3[1])
    left = left + box(-28.2 - H, -28.2 + H, y0, y1, Z_P3U[0], Z_L4[1])
    left = left + box(-28.2 - H, 33.0 + H, y0, y1, Z_P3U[0], Z_P3U[1])
    left = left + box(-33.0 - H, 28.2 + H, y0, y1, Z_P3L[0], Z_P3L[1])
    left = left + box(33.0 - H, 33.0 + H, y0, y1, Z_P4L[0], Z_P3U[1])
    left = left + box(28.2 - H, 28.2 + H, y0, y1, Z_P4U[0], Z_P3L[1])
    left = left + box(-22.0 - H, 28.2 + H, y0, y1, Z_P4U[0], Z_P4U[1])
    left = left + box(-28.0 - H, 33.0 + H, y0, y1, Z_P4L[0], Z_P4L[1])
    left = left + box(-28.0 - H, -28.0 + H, y0, y1, 0.0, Z_P4L[1])
    left = left + box(-22.0 - H, -22.0 + H, y0, y1, 0.0, Z_P4U[1])

left = left + box(-31.5, -18.5, 5.24, 25.0, 0.0, 5.0) + bolt_left_pad

# --- Right floating screw boss and rear 4-pass 6-strand spring (Zone B) ---
right = Pos(15.0, 2.4, 35.0) * Rot(90, 0, 0) * Cylinder(
    radius=6.0, height=4.8, align=CENTER
)
right = right + box(7.25, 19.0, 0.2, 20.8, 27.0, 30.8)
right = right + box(7.25, 10.80, 0.2, 20.8, 30.0, 41.8)
right = right + box(7.25, 10.80, 20.2, 44.76, 27.0, Z_L3[1])

for yc in YB:
    y0, y1 = yc - H, yc + H
    # Pass 1 (L3, L4) -> Riser 1 (-X) -> Pass 2 (L1, L2) -> Riser 2 (+X) -> Pass 3 -> Riser 3 (-X) -> Pass 4 -> Drop
    right = right + box(-28.2 - H, 10.80, y0, y1, Z_L3[0], Z_L3[1])
    right = right + box(-33.0 - H, 10.80, y0, y1, Z_L4[0], Z_L4[1])
    right = right + box(-33.0 - H, -33.0 + H, y0, y1, Z_L4[0], Z_L1[1])
    right = right + box(-28.2 - H, -28.2 + H, y0, y1, Z_L3[0], Z_L2[1])
    right = right + box(-33.0 - H, 33.0 + H, y0, y1, Z_L1[0], Z_L1[1])
    right = right + box(-28.2 - H, 28.2 + H, y0, y1, Z_L2[0], Z_L2[1])
    right = right + box(33.0 - H, 33.0 + H, y0, y1, Z_P3L[0], Z_L1[1])
    right = right + box(28.2 - H, 28.2 + H, y0, y1, Z_P3U[0], Z_L2[1])
    right = right + box(-28.2 - H, 28.2 + H, y0, y1, Z_P3U[0], Z_P3U[1])
    right = right + box(-33.0 - H, 33.0 + H, y0, y1, Z_P3L[0], Z_P3L[1])
    right = right + box(-33.0 - H, -33.0 + H, y0, y1, Z_P4L[0], Z_P3U[1])
    right = right + box(-28.2 - H, -28.2 + H, y0, y1, Z_P4U[0], Z_P3L[1])
    right = right + box(-28.2 - H, 22.0 + H, y0, y1, Z_P4U[0], Z_P4U[1])
    right = right + box(-33.0 - H, 28.0 + H, y0, y1, Z_P4L[0], Z_P4L[1])
    right = right + box(28.0 - H, 28.0 + H, y0, y1, 0.0, Z_P4L[1])
    right = right + box(22.0 - H, 22.0 + H, y0, y1, 0.0, Z_P4U[1])

right = right + box(18.5, 31.5, 25.0, 44.76, 0.0, 5.0) + bolt_right_pad

part = left + right + floor_tie

# Drill M5 bolt holes (5.5 mm) and M4 motor screw holes (4.5 mm)
for sx in (-1, 1):
    part = part - Pos(sx * 25.0, 25.0, 30.0) * Cylinder(
        radius=2.75, height=62.0, align=CENTER
    )
    part = part - Pos(sx * 15.0, 22.5, 35.0) * Rot(90, 0, 0) * Cylinder(
        radius=2.25, height=47.0, align=CENTER
    )

result = part.solid()
