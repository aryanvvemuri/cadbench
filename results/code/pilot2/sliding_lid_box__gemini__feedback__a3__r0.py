from build123d import (
    Align,
    Box,
    BuildPart,
    BuildSketch,
    Locations,
    Mode,
    Plane,
    Polygon,
    extrude,
)

# Overall envelope (closed): x in [-40, 40], y in [-25, 25], z in [0, 30]
outer_x = 80.0
outer_y = 50.0
outer_z = 30.0

# Block cavity: block occupies x in [-32, 32], y in [-18, 18], z in [3, 20]
# Small side clearance avoids grazing contact while keeping floor exact at z = 3.
cavity_x = 64.4  # x in [-32.2, 32.2]
cavity_y = 36.4  # y in [-18.2, 18.2]
cavity_z0 = 3.0
cavity_z1 = 22.0  # overlaps lid channel cutout above z = 20.6

# Uniform sliding clearance between box and lid (0.1 mm < gap < 1.0 mm)
gap = 0.4

# T-profile sliding lid (slides out towards +x)
lid_x0 = -35.6
lid_x1 = outer_x / 2  # 40.0 (flush with front when closed)
lid_z0 = 21.0  # 1.0 mm clearance above block top (z = 20.0)
lid_z1 = 24.6  # flange thickness = 3.6 mm
lid_z2 = outer_z  # 30.0 (flush with top when closed; neck height = 5.4 mm)
lid_flange_half_y = 22.4  # total flange width = 44.8 mm
lid_neck_half_y = 19.6  # total neck width = 39.2 mm; overhang = 2.8 mm/side

lid_profile = [
    (-lid_flange_half_y, lid_z0),
    (lid_flange_half_y, lid_z0),
    (lid_flange_half_y, lid_z1),
    (lid_neck_half_y, lid_z1),
    (lid_neck_half_y, lid_z2),
    (-lid_neck_half_y, lid_z2),
    (-lid_neck_half_y, lid_z1),
    (-lid_flange_half_y, lid_z1),
]

# Matching T-channel cutout in box (offset outward by `gap` on all mated faces)
channel_x0 = lid_x0 - gap  # -36.0 (leaves 4.0 mm upper back stop at x in [-40, -36])
channel_x1 = outer_x / 2 + 2.0  # 42.0 (open at +x end)
channel_z0 = lid_z0 - gap  # 20.6 (0.6 mm above block top)
channel_z1 = lid_z1 + gap  # 25.0 (retaining lip height = 5.0 mm)
channel_z2 = outer_z + 1.0  # 31.0 (open at top between retaining lips)
channel_flange_half_y = lid_flange_half_y + gap  # 22.8 (outer groove wall = 2.2 mm)
channel_neck_half_y = lid_neck_half_y + gap  # 20.0 (lip width = 5.0 mm)

channel_profile = [
    (-channel_flange_half_y, channel_z0),
    (channel_flange_half_y, channel_z0),
    (channel_flange_half_y, channel_z1),
    (channel_neck_half_y, channel_z1),
    (channel_neck_half_y, channel_z2),
    (-channel_neck_half_y, channel_z2),
    (-channel_neck_half_y, channel_z1),
    (-channel_flange_half_y, channel_z1),
]

with BuildPart() as box_builder:
    Box(outer_x, outer_y, outer_z, align=(Align.CENTER, Align.CENTER, Align.MIN))
    with Locations((0.0, 0.0, cavity_z0)):
        Box(
            cavity_x,
            cavity_y,
            cavity_z1 - cavity_z0,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
            mode=Mode.SUBTRACT,
        )
    with BuildSketch(Plane.YZ.offset(channel_x0)):
        Polygon(*channel_profile, align=None)
    extrude(amount=channel_x1 - channel_x0, mode=Mode.SUBTRACT)

with BuildPart() as lid_builder:
    with BuildSketch(Plane.YZ.offset(lid_x0)):
        Polygon(*lid_profile, align=None)
    extrude(amount=lid_x1 - lid_x0)

box_solids = box_builder.part.solids()
lid_solids = lid_builder.part.solids()
assert len(box_solids) == 1, f"Expected 1 box solid, got {len(box_solids)}"
assert len(lid_solids) == 1, f"Expected 1 lid solid, got {len(lid_solids)}"

result = {
    "box": box_solids[0],
    "lid": lid_solids[0],
}
