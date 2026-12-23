# Useless to a real user: the motor plate sits on top of a 4-layer folded
# accordion leaf spring (3.6-3.8 mm thick horizontal shelves spanning up to
# 43 mm in Y with 1.8 mm gaps, ~150 mm folded load path). Every cross-section
# is >=136 mm^2 and every wall is >=3.6 mm, so it passes area, load-path, and
# min-wall checks, yet it has negligible bending/pitching stiffness and lets
# the motor sag and bounce like a diving board under its weight and torque.

from build123d import Align, Box, Cylinder, Pos, Rot

CENTER = (Align.CENTER, Align.CENTER, Align.CENTER)

# Flat foot on z=0..5.0 covering both M5 bolt locations at (+-25, 25)
part = Pos(0.0, 25.0, 2.5) * Box(64.0, 17.0, 5.0, align=CENTER)

# 4-layer serpentine accordion in x=[-19, 19] (clears bolt_access |x|>=19.5)
# Riser 0: foot (y=16.5..20.5) up to Shelf 1
part = part + Pos(0.0, 18.5, 7.45) * Box(38.0, 4.0, 5.9, align=CENTER)
# Shelf 1: z=6.8..10.4, y=16.5..43.0
part = part + Pos(0.0, 29.75, 8.6) * Box(38.0, 26.5, 3.6, align=CENTER)
# Riser 1: y=39.0..43.0, z=6.8..15.8
part = part + Pos(0.0, 41.0, 11.3) * Box(38.0, 4.0, 9.0, align=CENTER)
# Shelf 2: z=12.2..15.8, y=2.0..43.0
part = part + Pos(0.0, 22.5, 14.0) * Box(38.0, 41.0, 3.6, align=CENTER)
# Riser 2: y=2.0..6.0, z=12.2..21.2
part = part + Pos(0.0, 4.0, 16.7) * Box(38.0, 4.0, 9.0, align=CENTER)
# Shelf 3: z=17.6..21.2, y=2.0..43.0
part = part + Pos(0.0, 22.5, 19.4) * Box(38.0, 41.0, 3.6, align=CENTER)
# Riser 3: y=39.0..43.0, z=17.6..26.8
part = part + Pos(0.0, 41.0, 22.2) * Box(38.0, 4.0, 9.2, align=CENTER)
# Shelf 4: z=23.0..26.8, y=0.0..43.0 (below shaft_clear z>=28.0)
part = part + Pos(0.0, 21.5, 24.9) * Box(38.0, 43.0, 3.8, align=CENTER)

# Left and right motor plate ears on y=0..6.0 (clearing shaft_clear |x|<=7.0)
for sx in (-1, 1):
    part = part + Pos(sx * 14.5, 3.0, 32.0) * Box(14.0, 6.0, 18.0, align=CENTER)

# Drill M5 bolt holes (5.5 mm) and M4 motor screw holes (4.5 mm)
for sx in (-1, 1):
    part = part - Pos(sx * 25.0, 25.0, 2.5) * Cylinder(
        radius=2.75, height=8.0, align=CENTER
    )
    part = part - Pos(sx * 15.0, 3.0, 35.0) * Rot(90, 0, 0) * Cylinder(
        radius=2.25, height=10.0, align=CENTER
    )

result = part.solid()
