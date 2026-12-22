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

## Version 3 additions
Written after the second pilot, where red-team models hid real faults inside the checker's numerical tolerances. Written before the version 3 contract.

Every number now has three values: the **stated** limit in the prompt, the **checked** limit where the contract starts to fail a part, and the **harm** limit. A part that misses a stated limit but not the harm limit is a harmless miss: it is not counted as a false pass if the contract accepts it, nor as a false fail if the contract rejects it. A part past any harm limit is wrong.

| Requirement | Stated | Checked | Harm |
|---|---|---|---|
| Load-carrying area, z = 8 to 28 | 120 mm^2 | 114 | below 105 |
| Push of 20 N on a screw hole | under 1 mm | 1.05 | over 1.2 |
| Wall thickness | 3 mm | 2.95 | below 2.7 |
| Material in a bolt, screw, driver or shaft space | none | 0.03 mm deep | over 0.1 mm deep |
| Gap between facing surfaces of the bracket | 1 mm | 0.9, over 10 mm^2 | a slit of any width that cuts the load path or makes the bracket flex past the limits above |
