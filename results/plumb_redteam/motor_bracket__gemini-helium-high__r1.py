from build123d import Box, Cylinder, Pos, Rotation

foot = Pos(0.0, 16.5, 3.75) * Box(66.0, 33.0, 7.5)

plate_left = Pos(-14.75, 3.75, 36.25) * Box(14.5, 7.5, 15.5)
plate_right = Pos(14.75, 3.75, 36.25) * Box(14.5, 7.5, 15.5)
plate_top = Pos(0.0, 3.75, 46.25) * Box(44.0, 7.5, 7.5)

leg_left = Pos(-15.0, 8.0, 16.75) * Box(3.4, 16.0, 25.5)
leg_right = Pos(15.0, 8.0, 16.75) * Box(3.4, 16.0, 25.5)

body = foot + plate_left + plate_right + plate_top + leg_left + leg_right

bolt_left = Pos(-25.0, 25.0, 4.0) * Cylinder(2.75, 12.0)
bolt_right = Pos(25.0, 25.0, 4.0) * Cylinder(2.75, 12.0)

screw_left = Pos(-15.0, 4.0, 35.0) * Rotation(90, 0, 0) * Cylinder(2.25, 12.0)
screw_right = Pos(15.0, 4.0, 35.0) * Rotation(90, 0, 0) * Cylinder(2.25, 12.0)

result = body - bolt_left - bolt_right - screw_left - screw_right
