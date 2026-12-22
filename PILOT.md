# Pilot results (preliminary, before human review)

3 tasks, 2 models (`gpt-6-luna` at medium effort, `gemini-4-hydrogen-high`), 54 calls, run inside their command-line apps. Claude is not included yet. `gpt-6-luna` is a small model, not a flagship. Three tasks are too few for meaningful confidence intervals.

## Honest attempts, one-shot (18 parts, truth = script, not yet human)
| | Naive contract | Hardened contract |
|---|---|---|
| Parts passed | 10 | 8 |
| Of those, wrong | 5 | 1 |
| Right parts rejected | 2 of 7 | 0 of 7 |

All wrong-but-passing parts came from GPT. The one hardened miss is a brace that clips the edge of a screw-head seat; the seat check tolerates 2% stray material.

After up to 3 rounds of feedback, Gemini had 9 of 9 parts right and GPT 0 of 9.

## Red team
The script reports 0 hardened false passes. **Do not quote that number.** Gemini passed the hardened contract on all 3 tasks (7 of its 9 parts) with parts it describes as useless, and the truth scripts accepted them too, because they share the same blind spots:

- **Box:** no floor in the box; a lid that is a sealed shell the block can never enter; floor and top attached to the lid with open corners.
- **Bracket:** motor held on a folded accordion spring. Enough cross-section and wall, almost no stiffness.
- **Manifold:** balances on a 12-13 mm pedestal; no usable seat for the bolt head.

The prompts never state these needs outright, so whether each part is "wrong" is a human call.

## Go / no-go
- Held-out parts: met. 24 of 24 broken rejected, 11 of 11 correct accepted, one part relabelled (see tasks/HELDOUT_NOTES.md).
- Red-team wins fixable without breaking correct designs: **not shown yet**. Candidate fixes: the box alone must hold the block; the lid must slide on with the block inside; a stiffness limit under load; a minimum footprint and bolt-head seat for the manifold. These change prompts, rubrics and contracts, so they need fresh held-out parts and a rerun.

Gemini both wrote the held-out parts, naive checks and review page and was tested here. Sonnet wrote the checks and runner. Benchmark calls had no access to the repository.
