# Held-out parts, version 2

Sonnet agents wrote all version 2 held-out parts from the prompts and rubrics only. Each count is the result when that set was first run.

| Set | Broken rejected | Correct accepted | What it changed |
|---|---|---|---|
| 1 (`heldout/`) plus 8 extra boxes (`heldout_extra/`) | 29 of 29 | 12 of 15 | Three manifolds were wrongly rejected: a coarse mesh that cracked, a tiny blend sliver counted as a thin wall, and a boolean failure counted as a rejection |
| 2 (`heldout_b/`) | 18 of 18 | 10 of 11 | `twin_strut_yoke` was wrongly rejected when a face failed to mesh; any meshing failure is now retried |
| 3 (`heldout_c/`, correct designs only) | - | 12 of 12 | Nothing. The only set that did not influence the final checker |

With the final checker, all 113 development and held-out parts get the right verdict from both the contract and truth (78 broken, 35 correct). The naive contract passes 31 of the 47 broken held-out parts.

No fresh broken parts were written after the last fix, so the 47 rejections were rechecked on known parts. The rerun's red team then beat this contract 8 times: hand-written broken parts did not probe its tolerances. See PILOT.md.

# Held-out parts, version 1

Gemini wrote both sets from the prompts and rubrics only. The contract files and checker code did not change after the first freeze. The truth scripts did.

- **Set 1 (`v1/heldout/`)**, 6 labelled correct and 12 broken. Two files crashed while building; Gemini repaired them. Truth wrongly reported a leak in `curved_chamber_block` because one voxel ray clipped a triangle edge. Fixed in `_truthlib.py`.
- **Set 2 (`v1/heldout2/`)**, written because of that fix, 6 labelled correct and 12 broken. `valid/y_bypass_crescent_manifold` is **mislabelled**: its bore bend (radius 4, centre (-14, -8)) is 5.66 mm from the re-entrant outer edge at (-10, -12), leaving 1.66 mm of wall where 2.5 is required. It is counted as broken-by-accident and left out of both rates. Truth had missed it; the manifold truth now measures the shortest passage-to-outside distance.

Known weakness in the hardened contract: `min_wall` only counts opposed faces within about 45 degrees. It caught the part above at the contract's mesh resolution, but not at a much finer one. Thin material at an inside corner can slip through.

No third set was written after the second truth fix, so truth has been checked against known parts, not fresh ones, since that change.
