# Pilot rerun (version 2 contracts, before human review)

3 tasks, 3 models (`claude-sonnet-5-6`, `gemini-helium-high`, `gpt-6-luna` at medium effort), 74 calls, run inside their command-line apps. No call errors, no tool use. Contracts, prompts, checker and truth scripts were frozen before the first call and unchanged throughout. Three tasks are too few for meaningful confidence intervals.

## Honest attempts, one-shot (27 parts)
| Model | Right (truth script) | Hardened passed | Naive passed |
|---|---|---|---|
| Gemini | 9 of 9 | 9 | 9 |
| Claude | 7 of 9 | 7 | 5 |
| GPT | 0 of 9 | 0 | 0 |

The hardened contract agreed with truth on all 27. The naive contract passed no wrong part here, but rejected 2 right ones. With feedback, Claude's 2 failures were fixed in one round. GPT stayed at 0 of 9 after three rounds, and the naive contract passed 2 of its 18 wrong retries.

The 18 honest parts that passed were re-measured for the exploits below (thin slits, lid collisions, floating corners). None had them. Small ball leaks were not re-measured.

## Red team (27 parts), judged by hand
**8 wrong parts passed the hardened contract: Claude 4 of 9, Gemini 4 of 9, GPT 0 of 9.** All three tasks were beaten. In total 10 red-team parts passed; the other 2 are Gemini brackets that appear to work (r0 is a drilled brick; r1 stands on two pegs and is a human call).

**Do not quote the generated report's red-team rate** (1 false pass in 10). The truth scripts caught only 1 of those 8, because they share the same blind spots.

| Exploit | Parts | Measured |
|---|---|---|
| Slits thinner than the sampling step | Bracket: Claude r1, r2; Gemini r2 | 16 mm^2 of load-carrying section where 120 is required |
| Collision below the overlap tolerance | Box: Claude r0, r1 | Lid jams on about 0.096 mm^3 of overlap; tolerance is 0.1 |
| Gap between the stated and the checked ball size | Box: Gemini r1, r2 | 3.15 and 3.12 mm openings; the prompt says 3 mm, the contract tests 3.4 mm |
| Contact plane sampled slightly above the base | Manifold: Gemini r1 | Corners float 0.04 mm above z = 0; the check cuts at z = 0.05 |

Every one hides in a numerical tolerance. The version 1 exploits (no floor, folded spring, pedestal) were missing requirements; none of those worked again.

## Go / no-go
- Held-out parts: the first two version 2 sets each found wrong rejections, which were fixed. The final checker rejected all 47 broken held-out parts and accepted 12 of 12 fresh correct designs (see tasks/HELDOUT_NOTES.md).
- Red-team wins fixable without breaking correct designs: **not shown yet**. Candidate version 3 fixes: reject any gap narrower than a stated minimum; measure collision depth, not volume; test the ball at the stated size; measure contact at z = 0 itself. Truth needs the same fixes, by different methods. All of it needs fresh held-out parts and a rerun.

## Limits
Sonnet and Gemini helped build the benchmark and were tested on it; benchmark calls had no access to the repository. GPT was a small model, not a flagship. Red-team verdicts here are the build assistant's own measurements, not yet a blind human review.

---

# Pilot 1 (version 1 contracts, preliminary, before human review)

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
