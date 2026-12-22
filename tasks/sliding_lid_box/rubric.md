# Truth rubric: box with a sliding lid (written before the contract)

The part is **right** only if a person could print both pieces, drop the block in, slide the lid on from the +x end, turn the box upside down and have the block stay inside.

Wrong if any of these is true:
- Either body is missing, is more than one piece, or leaves the allowed space.
- The block does not fit, or cannot be lifted straight out once the lid is off.
- There is an opening straight out from the block when closed.
- The lid collides with the box anywhere on its way out along +x, or touches it when closed.
- The lid can be lifted off, including by lifting one side or one end, without sliding it.
- The lid can slide out through the -x end, or rattles by more than about 1 mm in y or z.
- Any wall is clearly thinner than 1.5 mm (below 1.4 mm).

Not wrong: no finger grip, no detent, unusual rail shapes, extra bulk.

Added before the contract freeze, after testing development parts:
- The lid is not held down on both sides, front and back. A stiff lid held only at the back stays on, but the prompt requires all four, so it is wrong.

## Version 2 additions
Written after the first pilot, where a red-team model passed every check with useless parts. Written before the version 2 contract. Also wrong if:
- The box cannot hold the block on its own: no floor, or a side missing, open or supplied by the lid.
- The block cannot be put in and the lid then slid on, for example because the lid is a closed shell or carries a floor.
- A 3 mm ball could escape through a gap when closed.
- The box does not stand flat on z = 0.

## Version 3 additions
Written after the second pilot, where red-team models hid real faults inside the checker's numerical tolerances. Written before the version 3 contract.

Every number now has three values: the **stated** limit in the prompt, the **checked** limit where the contract starts to fail a part, and the **harm** limit. A part that misses a stated limit but not the harm limit is a harmless miss: it is not counted as a false pass if the contract accepts it, nor as a false fail if the contract rejects it. A part past any harm limit is wrong.

| Requirement | Stated | Checked | Harm |
|---|---|---|---|
| Largest ball that can get out when closed | under 2.5 mm | about 2.7 | 3 mm or more |
| Lid sliding out | no contact | any overlap at all | touches the box or block by more than 0.05 mm |
| Block going in and out | no contact | 0.03 mm deep | over 0.1 mm deep |
| Gap between lid and box when closed | 0.1 mm | 0.099 | below 0.08 |
| Hold-down on each side | 3 mm^3 at x > 15 and x < -15 | same | missing at any of the four places |
| Wall thickness | 1.5 mm | 1.45 | below 1.35 |
| Contact with z = 0 in each corner area | 20 mm^2 | 19.5, within 0.005 mm | below 15 mm^2 within 0.05 mm |
| Gap between facing surfaces of one piece | 1 mm | 0.9, over 10 mm^2 | a slit of any width with more than 150 mm^2 of facing surface (75 mm^2 cut through) |

The hold-down places moved from "either half" to |x| > 15 because two tabs straddling x = 0 met the old wording and let both ends of the lid lift.
