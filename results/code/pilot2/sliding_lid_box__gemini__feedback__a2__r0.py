from build123d import Align, Box, Pos


def make_box(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float):
    """Create an axis-aligned solid box spanning [x0, x1] x [y0, y1] x [z0, z1]."""
    return Pos(x0, y0, z0) * Box(
        x1 - x0,
        y1 - y0,
        z1 - z0,
        align=(Align.MIN, Align.MIN, Align.MIN),
    )


# Envelope: x in [-40, 40], y in [-25, 25], z in [0, 30]
# Block clearance space: x in [-32, 32], y in [-18, 18], z in [3, 20]
# Uniform clearance between lid and box groove: 0.5 mm
# Minimum wall thickness anywhere in either part: 3.0 mm (box) / 4.0 mm (lid)

# Build the box by subtracting the cavity, sliding groove, and front top opening
box = make_box(-40.0, 40.0, -25.0, 25.0, 0.0, 30.0)

# Main interior cavity open upward (leaves 3.0 mm floor, 7.5 mm end walls, 6.5 mm side walls)
box = box - make_box(-32.5, 32.5, -18.5, 18.5, 3.0, 31.0)

# Horizontal sliding-lid groove open at +x, stopped by 4.0 mm back wall at x = -36.0
# Leaves 3.0 mm outer walls behind groove (|y| in [22.0, 25.0]) and 3.5 mm top rails (z in [26.5, 30.0])
box = box - make_box(-36.0, 41.0, -22.0, 22.0, 21.5, 26.5)

# Open the top between the side rails above the front wall (front wall rises to z = 21.5 > 20.0)
box = box - make_box(32.0, 41.0, -18.5, 18.5, 22.0, 31.0)

# Sliding lid (75.5 x 43.0 x 4.0 mm) seated inside the groove with 0.5 mm clearance on all enclosed faces
lid = make_box(-35.5, 40.0, -21.5, 21.5, 22.0, 26.0)

# Extract single Solid instances
box = box.solids()[0]
lid = lid.solids()[0]

result = {
    "box": box,
    "lid": lid,
}
