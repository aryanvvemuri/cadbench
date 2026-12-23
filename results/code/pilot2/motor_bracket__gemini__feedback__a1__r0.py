import math
from build123d import Align, Box, Cylinder, Pos, Rot


def make_slope_cutter(y0: float, z0: float, y1: float, z1: float):
    """Half-space cutter removing material above the line from (y0, z0) to (y1, z1)."""
    theta = math.degrees(math.atan2(z0 - z1, y1 - y0))
    return (
        Pos(0.0, y0, z0)
        * Rot(-theta, 0.0, 0.0)
        * Box(200.0, 200.0, 200.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    )


# Base foot: flat on z = 0, 7 mm thick, x in [-34.5, 34.5], y in [0, 35.0]
foot = Box(69.0, 35.0, 7.0, align=(Align.CENTER, Align.MIN, Align.MIN))

# Motor plate: flat on y = 0, 7 mm thick, x in [-34.5, 34.5], z in [0, 47.0]
plate = Box(69.0, 7.0, 47.0, align=(Align.CENTER, Align.MIN, Align.MIN))

# Central stiffening pedestal between bolt clearance columns and below shaft clearance:
# x in [-18.5, 18.5], y in [4.0, 34.0], z in [4.0, 26.5], sloped from (20.0, 26.5) to (34.0, 10.0)
pedestal = Pos(0.0, 4.0, 4.0) * Box(
    37.0, 30.0, 22.5, align=(Align.CENTER, Align.MIN, Align.MIN)
) - make_slope_cutter(20.0, 26.5, 34.0, 10.0)

# Outer gussets outside screw driver clearance columns and in front of bolt clearance columns:
# |x| in [21.0, 33.5], y in [4.0, 18.5], z in [4.0, 46.5], sloped from (7.0, 46.5) to (18.5, 10.0)
gusset_cutter = make_slope_cutter(7.0, 46.5, 18.5, 10.0)
left_gusset = (
    Pos(-27.25, 4.0, 4.0)
    * Box(12.5, 14.5, 42.5, align=(Align.CENTER, Align.MIN, Align.MIN))
    - gusset_cutter
)
right_gusset = (
    Pos(27.25, 4.0, 4.0)
    * Box(12.5, 14.5, 42.5, align=(Align.CENTER, Align.MIN, Align.MIN))
    - gusset_cutter
)

bracket = foot + plate + pedestal + left_gusset + right_gusset

# M5 bolt holes: 5.5 mm diameter, vertical, centred at (-25, 25) and (25, 25)
for bx in (-25.0, 25.0):
    bracket = bracket - (
        Pos(bx, 25.0, -1.0)
        * Cylinder(2.75, 11.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    )

# M4 motor screw holes: 4.5 mm diameter, parallel to Y, centred at (-15, 35) and (15, 35)
for sx in (-15.0, 15.0):
    bracket = bracket - (
        Pos(sx, -1.0, 35.0)
        * Rot(-90.0, 0.0, 0.0)
        * Cylinder(2.25, 11.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    )

# Motor shaft and coupling clearance: >14 mm diameter (14.4 mm cut) along Y at (0, 35)
bracket = bracket - (
    Pos(0.0, -1.0, 35.0)
    * Rot(-90.0, 0.0, 0.0)
    * Cylinder(7.2, 47.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
)

result = bracket.solids()[0]
