# Truth rubric: motor bracket (written before the contract)

The part is **right** only if a person could use it: set it on a table, bolt it down with two M5 bolts and a straight driver, screw the motor on from the front, and run the shaft without the bracket flexing or rubbing.

Wrong if any of these is true:
- It is not one piece, or it leaves the allowed space.
- An M5 bolt cannot pass through the foot at either position, its head has nothing flat to clamp, or the driver cannot reach it.
- An M4 screw cannot pass through the plate at either position, its head has nothing flat to clamp, or the driver cannot reach it.
- The foot does not touch z = 0 around the bolts, or the plate does not touch y = 0 around the screws.
- Anything enters the shaft's clear cylinder.
- The load path from the screws to the bolts necks down below 120 mm^2 anywhere from z = 8 to z = 28. Dangling or decorative material does not count.
- Any wall is clearly thinner than 3 mm (below 2.8 mm).

Not wrong: ugly, heavy, unusual, extra holes, ribs or fillets.

## Version 2 additions
Written after the first pilot, where a red-team model passed every check with useless parts. Written before the version 2 contract. Also wrong if:
- The motor is not held rigidly (prompt requirement 9): springs, folded strips, or long thin arms between the screws and the bolts.
