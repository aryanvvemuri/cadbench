# Box with a sliding lid

Design a two-piece box: an open-topped box and a lid that slides on along the X axis. Model both pieces in the **closed** position.

**Frame.** The box stands on z = 0, centred on x = 0, y = 0. The lid opens by sliding towards +x.

**Requirements**
1. Two bodies, `box` and `lid`, each one solid piece. The box is a complete open-topped box on its own (see 9). Together, closed, they stay inside x from -40 to 40, y from -25 to 25, z from 0 to 30.
2. The box holds a block that fills x from -32 to 32, y from -18 to 18, z from 3 to 20. That space is empty in both bodies when closed.
3. With the lid removed, the block lifts straight up out of the box without hitting it. The block may rest on the floor and touch the walls.
4. When closed, the block is fully enclosed: looking outwards from any point on the block's faces, straight along x, y or z, you always see the box or the lid.
5. The lid slides from closed to fully removed in a straight line towards +x (90 mm of travel) without touching the box.
6. Closed, there is a gap of at least 0.1 mm between lid and box everywhere.
7. Closed, the lid is captured and not loose: moving it 1 mm in any of the directions -x, +y, -y, +z or -z makes it hit the box. For +z it must be held down on both long sides (y > 0 and y < 0), and on each side both near the front (x > 15) and near the back (x < -15). These are solid stops, not slivers: pushed 1 mm that way, the two would overlap by at least 5 mm^3, and for +z by at least 3 mm^3 at each of the four places.
8. No wall thinner than 1.5 mm in either piece. Edges where two faces meet at 35 degrees or more are not walls.
9. The box holds the block without the lid: looking outwards from the block's bottom and four sides, straight along -z, -x, +x, -y or +y, you always see the box itself.
10. The lid slides on and off (requirement 5) with the block sitting in the box, without touching the block.
11. When closed, no gap or opening anywhere is big enough for a 2.5 mm ball to get from the block's space to the outside.
12. The box stands flat: it touches z = 0 in all four corner areas (|x| > 20 and |y| > 10), over at least 20 mm^2 in each.
13. No slits: wherever two surfaces of the same piece face each other across empty space, the gap between them is at least 1 mm. Surfaces that run together into a corner are fine. The gap between the lid and the box is not limited by this rule.
