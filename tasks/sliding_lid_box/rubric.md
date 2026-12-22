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
