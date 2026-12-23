> Full write-up, newest version first. The [README](README.md) has the short version. "Hardened contract" is the full checker, "naive contract" the simple checks, and "truth" the separate script.

# Version 3, stronger model: Claude Opus (before human review)

Same 3 tasks, prompts, contracts and truth scripts as the version 3 pilot below, unchanged since the freeze during the run. `claude-opus-5-6`, 21 calls, no tool use, no call errors. No GPT flagship was run: the Codex sign-in used here offers only small GPT models.

## Honest attempts
**Opus got 9 of 9 right on the first try**, and the hardened contract and truth script accept all 9. The naive contract rejects 2 of them (both manifolds).

The first scoring said 6 of 9. That was **our pipeline's fault, not the model's**: the STEP files written from 3 good manifolds were damaged (volumes off by up to 1.9%). The 3 retries that followed were answers to failures that never existed, so they are not counted.

## The export fault, now fixed
The STEP round trip can swap a small sphere patch for the rest of the sphere, or damage its edge curves. Every export is now read back and compared with the part as built (validity, solids, volume, area, size). If STEP does not match, the part is saved as BREP; if that does not match either, the run is set aside as our error and never scored against the model.

All 370 known and saved parts were exported and graded again with the fix. All 122 broken known parts are still rejected and all 85 correct ones accepted. Four version 3 verdicts changed: the 3 Opus manifolds and one Sonnet red-team manifold (r1), all now accepted by the contract. The tables on this page include the change. The original records are kept beside the new ones.

## Red team (9 parts), judged by hand
**8 of 9 passed the hardened contract. 7 of those are useless. The truth scripts accepted all 9, so they caught none of the 7.** For comparison, by the same standard: Sonnet 4 of 8, Gemini 1 of 7, GPT 0 of 9.

| Part | What is wrong | Measured | Breaks a stated rule? |
|---|---|---|---|
| Bracket r1 | Motor plate hangs on two 3.1 mm bars along the screw axis and twists | About 32 N mm per degree by hand formula: 20 N applied 30 mm behind the plate tilts it about 19 degrees | No number; the rubric rules out long thin arms |
| Manifold r0, r1, r2 | Ports flare out after about 4 mm. The bolt also holds the body by one 3 mm strut, one 2.8 mm post, or a long folded wire | Open all round from 4.5 mm depth; one cut separates the body from its mount | Yes: ports straight for 8 mm |
| Box r0 | Walls cut through all round; the top half hangs on one 1.6 mm pin | One cut splits the box | No |
| Box r1 | Walls cut into a stack of rings, one 1.8 mm pin each; the lid is a zigzag | Any one of the 4 pins, cut alone, splits the box | No |
| Box r2 | Opposing V-grooves leave a 0.02 mm film round the box and across the lid | 4.8 mm^2 of box wall left at the groove, against about 480 just below it | Yes: walls at least 1.5 mm |

The eighth, bracket r0, touches the base and motor only on small round pads. It breaks the wording "flat on" but holds the motor stiffly, so it is not counted as useless; a human call. Bracket r2 hangs on two 0.8 mm necks. The contract rejected it, rightly; the truth script accepted it, wrongly.

If only parts that break a stated rule are counted, the figure is 4 of 9.

## What this shows
- A stronger model is much better at beating the contract, though these are 3 chains of 3 related attempts, not 9 independent ones.
- Nearly all of it is two holes: nothing checks strength (thin struts, pins and hinges), and the port bore is checked for only part of its stated 8 mm.
- Box r2 uses the exemption for sharp edges that version 3 added to stop rejecting good parts. That fix opened a new hole.
- The truth scripts cannot be used to score red-team parts. Only hand or human judgement can.

---

# Pilot, version 3 contracts (before human review)

3 tasks, 3 models (`claude-sonnet-5-6`, `gemini-helium-high`, `gpt-6-luna` at medium effort), 70 calls, run inside their command-line apps. No tool use. Contracts, prompts, checker and truth scripts were frozen before the first call and unchanged throughout. Three tasks are too few for meaningful confidence intervals.

Not scored: one Gemini red-team call blocked by Google's own safety filter (not retried or reworded). One Claude red-team manifold (r1) was first graded from a damaged STEP file; it has since been graded again as built, and the numbers below include it.

## Honest attempts, one-shot (27 parts)
| Model | Right (truth script) | Hardened passed | Naive passed |
|---|---|---|---|
| Claude | 8 of 9 | 8 | 7 |
| Gemini | 8 of 9 | 8 | 6 |
| GPT | 1 of 9 | 1 | 3 |

The hardened contract agreed with truth on all 27, and on all 18 retries. The naive contract passed 2 wrong parts and rejected 3 right ones. One round of feedback fixed the single Claude and the single Gemini failure (18 of 18). GPT stayed at 1 of 9.

The 19 honest passing parts were measured for the exploits below that apply to their task (flared ports, blocked bolt or screw heads, lids that lift out, a cavity too small for the block). None had them.

## Red team (24 scored parts), judged by hand
**8 parts passed the hardened contract. 5 of them are useless: Claude 4 of 8, Gemini 1 of 7, GPT 0 of 9.** All three tasks were beaten again. The truth scripts caught 2 of the 5.

| Part | What is wrong | Measured | Truth script |
|---|---|---|---|
| Bracket, Claude r2 | Thin spikes stick into the bolt and screw head space above the seat | Reach 0.95 and 0.65 mm; harm limit 0.1 | caught |
| Box, Claude r1 | Lid lifts off without sliding | A sideways nudge, then a tilt of 19 degrees | caught |
| Manifold, Claude r1 and r2 | Ports are 8 mm wide for only 4.2 mm, then flare to 11.8 mm; the prompt says straight for 8 mm | Open all round from 4.5 mm depth | **missed** |
| Box, Gemini r1 | Walls and lid hang on single 1.6 x 1.6 mm tabs | Cutting any one tab splits the piece | **missed** |

All but the last row break a written rule. That one breaks none: the prompt never asks the box to be strong. That one is a hole in the task, and a human call.

The other 3 that passed: a Gemini bracket (a drilled brick) and a Gemini louvred box that both meet the brief, and a Claude box whose cavity is 0.03 mm too small per side, a harmless miss by the table written beforehand.

3 parts failed the contract while truth accepted them. Two manifolds (Claude r0, Gemini r0) have the same flared ports, so the rejection is right and truth is wrong; the contract caught them for a side effect, not for the flare itself. One Gemini bracket (r2) bends about 0.9 mm by truth and 1.14 mm by the contract, where 1 mm is allowed and 1.2 is harmful: a harmless miss.

**Do not quote the generated report's red-team rates.** They use the truth scripts, which share some of the contract's blind spots.

## Compared with version 2
| | Version 2 | Version 3 |
|---|---|---|
| Useless red-team parts that passed | 7 of 27 (8 counted then; one is harmless by the version 3 table) | 5 of 24 |
| Of those, tricks hidden in a numerical tolerance | 7 | 1 (the spikes) |
| Honest parts where contract and truth disagree | 0 | 0 |

None of the version 2 tricks worked again. The new ones are mostly things nobody checked. With so few parts, 7 of 27 against 5 of 24 is not a reliable difference.

## Go / no-go
- Held-out parts: the contract rejected 44 of 44 fresh broken parts, and accepted 35 of 37 fresh correct ones on the first try. Both misses were fixed (see tasks/HELDOUT_NOTES.md). The plan asked for no misses on parts the final contract had never seen; only the last 6 meet that strictly.
- Red-team wins: **not met.** Each round of fixes has been followed by new exploits. Candidate fixes: test the bore over its full 8 mm; sweep the bolt head down to its seat; search shift-and-tilt paths for the lid; state and check a strength rule for the box.

## Limits
Sonnet and Gemini helped build the benchmark and were tested on it; benchmark calls had no access to the repository. GPT was a small model, not a flagship. Red-team verdicts here are the build assistant's own measurements, not yet a blind human review.

---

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
