# Held-out parts: what happened

Gemini wrote both sets from the prompts and rubrics only. The contract files and checker code did not change after the first freeze. The truth scripts did.

- **Set 1 (`heldout/`)**, 6 labelled correct and 12 broken. Two files crashed while building; Gemini repaired them. Truth wrongly reported a leak in `curved_chamber_block` because one voxel ray clipped a triangle edge. Fixed in `_truthlib.py`.
- **Set 2 (`heldout2/`)**, written because of that fix, 6 labelled correct and 12 broken. `valid/y_bypass_crescent_manifold` is **mislabelled**: its bore bend (radius 4, centre (-14, -8)) is 5.66 mm from the re-entrant outer edge at (-10, -12), leaving 1.66 mm of wall where 2.5 is required. It is counted as broken-by-accident and left out of both rates. Truth had missed it; the manifold truth now measures the shortest passage-to-outside distance.

Known weakness in the hardened contract: `min_wall` only counts opposed faces within about 45 degrees. It caught the part above at the contract's mesh resolution, but not at a much finer one. Thin material at an inside corner can slip through.

No third set was written after the second truth fix, so truth has been checked against known parts, not fresh ones, since that change.
