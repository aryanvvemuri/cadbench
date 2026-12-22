# Version 3

Written by agents who saw only the prompt and rubric, judged once by the contract as it stood, in
this order. "First try" is that first judgement; nothing below counts a part again after a fix.

| Set | Parts | Contract, first try | Truth, first try |
|---|---|---|---|
| `heldout_d` (all tasks) | 24 broken, 15 correct | 39 of 39 | 37 of 39 |
| `heldout_e` boxes and manifolds (slits, tiny leaks) | 8 broken, 2 correct | 10 of 10 | 10 of 10 |
| `heldout_e` brackets, `heldout_f` manifolds (wavy and spline shapes) | 7 correct | 6 of 7 | 6 of 7 |
| `heldout_f` brackets and boxes, `heldout_g` manifolds (wall rule) | 9 broken, 10 correct | 18 of 19 | 19 of 19 |
| `heldout_h` manifolds (narrow passages) | 3 broken, 3 correct | 6 of 6 | 6 of 6 |
| **Total** | **44 broken, 37 correct** | **44 of 44, 35 of 37** | **42 of 44, 36 of 37** |

The contract never accepted a broken part. Its two mistakes were correct manifolds it rejected.

What was changed, in order:

1. Truth missed a lid nearly cut in two by a slanted slit (limit 400 mm^2 of facing surface, now 150)
   and a 0.15 mm pinhole to the bolt hole (new test with the ports plugged). Checked on `heldout_e`.
2. The contract rejected `corrugated_thin_wall` partly for a wrong reason: the kernel's volume of a
   wavy solid is about 1 % off, which looked like a failed boolean. Volumes are now measured again
   on a mesh. The part is counted as right above, since it is broken and its wall check also failed.
3. `lofted_body_curved_chamber` was rejected: edges of 34-35 degrees counted as thin walls, and truth
   crashed on needle-thin triangles. Faces now count as a wall within 30 degrees of parallel, and the
   prompts say edges of 35 degrees or more are not walls. Checked on the wall rule set.
4. `spline_pipes_into_bore` was rejected: nodes closer than 1e-5 mm were welded together, then a
   sliver where two passages graze read as a 0 mm bore. Smaller weld distances are tried as a
   fallback, and less than 1 mm^2 of such surface is ignored. Checked on `heldout_h`.

`heldout_f/export_fault/spline_horn_passages.py` is not scored. It is valid when built, but the STEP
round trip replaces a sphere patch by its complement, so the file the grader sees is not a valid
solid. Its author changed the sphere poles; that version (`spline_horn_passages_v2.py`) is the one
counted above. A model run that fails this way should be reported apart, not as a wrong part.

Because each fix followed a hidden part, the parts in rows 1, 3 and 4 are now known parts. Only the
last row was judged by the final contract without any later change.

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
