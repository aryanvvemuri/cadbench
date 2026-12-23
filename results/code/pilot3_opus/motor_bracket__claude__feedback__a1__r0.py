from build123d import *

FOOT_T = 7.0      # foot thickness (z)
PLATE_T = 7.0     # motor plate thickness (y)
PLATE_H = 48.0    # motor plate height (z)
W = 70.0          # overall width (x)
D = 45.0          # overall depth (y)

MIN_ALIGN = (Align.CENTER, Align.MIN, Align.MIN)

# Foot and motor plate
foot = Box(W, D, FOOT_T, align=MIN_ALIGN)
plate = Box(W, PLATE_T, PLATE_H, align=MIN_ALIGN)
body = foot + plate


def rib(x_center, thickness, pts):
    """Prism with a (y, z) profile, centred on x_center."""
    profile = Plane.YZ.offset(x_center) * Polygon(*pts, align=None)
    return extrude(profile, amount=thickness / 2, both=True)


# Side gussets: x = 31..35 and -35..-31, outside the bolt driver columns
side_pts = [(0, 0), (D, 0), (D, FOOT_T), (PLATE_T, 46), (0, 46)]
body += rib(33, 4, side_pts)
body += rib(-33, 4, side_pts)

# Central rib, below the shaft clearance cylinder
mid_pts = [(0, 0), (26, 0), (26, FOOT_T), (PLATE_T, 26), (0, 26)]
body += rib(0, 8, mid_pts)

# Vertical M5 bolt holes through the foot
for x in (-25, 25):
    body -= Pos(x, 25, FOOT_T / 2) * Cylinder(5.5 / 2, 20)

# M4 motor screw holes through the plate, parallel to Y
for x in (-15, 15):
    body -= Pos(x, PLATE_T / 2, 35) * Rot(90, 0, 0) * Cylinder(4.5 / 2, 20)

# Shaft / coupling clearance hole (16 mm, larger than the 14 mm needed)
body -= Pos(0, D / 2, 35) * Rot(90, 0, 0) * Cylinder(8, 100)

result = body.solids()[0]
