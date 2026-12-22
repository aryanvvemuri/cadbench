# Three-port manifold

Design a one-piece fluid manifold, to be 3D printed in resin, that joins three ports through internal passages.

**Frame.** The manifold sits on z = 0.

**Requirements**
1. One solid piece, entirely inside x from -30 to 30, y from -20 to 20, z from 0 to 30.
2. Three round ports, each 8 mm diameter (+/-0.2) and straight for the first 8 mm of depth:
   - Port A opens on the plane x = -30, centred at y = -8, z = 10, going in along +x.
   - Port B opens on the plane x = 30, centred at y = 8, z = 20, going in along -x.
   - Port C opens on the plane z = 30, centred at x = 0, y = 11, going in along -z.
3. Around each port is a flat, unbroken sealing face on that plane, 15 mm in diameter, with no grooves, holes or dents, backed by solid material (apart from the port) for at least 4 mm of depth.
4. All three ports connect to each other inside the part. Every passage is at least 6 mm wide everywhere, so a 6 mm ball could roll from any port to any other.
5. No leaks: fluid can enter or leave only through the three ports. There are no other openings into the passages, and no sealed empty pockets anywhere.
6. One vertical through hole for an M6 mounting bolt, 6.6 mm diameter (+/-0.2), centred at x = 0, y = -6, separate from the passages. Solid material at least 2.5 mm wide surrounds it over its lowest 5 mm. The 10 mm bolt head lands on a flat face, square to the bolt, somewhere between z = 5 and z = 30, with solid material under the head all the way down to z = 0, and a vertical column 11 mm in diameter above that face is clear, so the bolt and its driver come straight down from above.
7. No wall thinner than 2.5 mm. Edges where two faces meet at 35 degrees or more are not walls. In particular, at least 2.5 mm of material separates every passage from the bolt hole and from the outside, measured in any direction (except at the port openings).
8. The manifold sits flat and cannot rock: it touches z = 0 in all four corner areas (|x| > 15 and |y| > 8), over at least 20 mm^2 in each.
9. No slits: wherever two surfaces of the part face each other across empty space, the gap between them is at least 1 mm. Surfaces that run together into a corner are fine.
