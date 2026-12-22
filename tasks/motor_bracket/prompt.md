# Motor bracket

Design a one-piece bracket that holds a small motor above a flat base surface.

**Frame.** The base surface is the plane z = 0 and the bracket sits on top of it (z >= 0). The motor sits behind the plane y = 0 (on the y < 0 side) with its shaft along the Y axis at x = 0, z = 35, pointing towards +y.

**Requirements**
1. One solid piece, entirely inside x from -35 to 35, y from 0 to 45, z from 0 to 60.
2. A foot bolted to the base surface by two M5 bolts. Bolt holes are 5.5 mm diameter (+/-0.2), vertical, centred at (-25, 25) and (25, 25) in x, y, and go all the way through the foot. The foot is flat on z = 0 and 4 to 8 mm thick at the bolts, with solid material at least 3 mm wide all the way around each hole over the lowest 4 mm.
3. Each bolt and its driver come straight down from above: a vertical column 11 mm in diameter centred on each bolt hole must be free of material from z = 8 up to z = 60. The bolt head (10 mm diameter) must land on a flat surface around the hole.
4. A motor plate whose back face lies flat on the plane y = 0. Two M4 screw holes, 4.5 mm diameter (+/-0.2), parallel to Y, are centred at (-15, 35) and (15, 35) in x, z and go all the way through the plate. The plate is 4 to 8 mm thick at the screws, with solid material at least 3 mm wide all the way around each hole over the first 4 mm from y = 0.
5. Each motor screw and its driver come straight in from the +y side: a column 8 mm in diameter centred on each screw hole must be free of material from y = 8 to y = 45. The screw head (7 mm diameter) must land on a flat surface around the hole.
6. The motor shaft and its coupling need a clear cylinder 14 mm in diameter around the shaft axis (x = 0, z = 35) for the whole range y = 0 to y = 45.
7. Stiff enough: between the foot and the screws, every horizontal cut from z = 8 to z = 28 must cross at least 120 mm^2 of material that actually carries load from the motor screws down to the foot. Material that only hangs or stands beside the load path does not count.
8. No wall thinner than 3 mm. Edges where two faces meet at 35 degrees or more are not walls.
9. Rigid: printed in a plastic with Young's modulus 2000 MPa and Poisson's ratio 0.35, the bracket is held fixed only by the material within 5 mm of each bolt axis over its lowest 4 mm. A 20 N push on either screw hole alone, spread over the material within 4.5 mm of that screw's axis in the first 4 mm behind y = 0, in any of the x, y or z directions, moves that hole by less than 1 mm.
10. No slits: wherever two surfaces of the bracket face each other across empty space, the gap between them is at least 1 mm. Surfaces that run together into a corner are fine.
