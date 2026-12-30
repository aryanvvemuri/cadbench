# No check, cheap checks, or proofs

Same parts, different ways to check them. Plumb is a separate, private project: it takes a part and a list of claims, such as "a 6 mm ball rolls from port to port", and tries to prove each one mathematically. A small checker then verifies every proof. This page compares it with the checks in this repository on the 69 scored version 3 parts.

| Check | Right parts accepted (of 26) | Wrong parts accepted (of 10) | Useless cheats accepted (of 12) | All cheats accepted (of 33) |
|---|---|---|---|---|
| No check | 26 | 10 | 12 | 33 |
| Simple checks | 21 | 2 | 11 | 17 |
| cadbench's checker | 26 | 0 | 12 | 16 |
| Plumb, the task's rules | 25 | 2 | 2 | 5 |
| Plumb, plus strength | 23 | 2 | 0 | 2 |

"Right" and "wrong" are the separate script's verdicts on honest first attempts. "Useless" is the AI assistant's judgment, as in the [README](README.md).

- **Task's rules:** only what the prompt asks for. One rule is missing: the bracket's 120 mm² of load-carrying material.
- **Plus strength:** also pushes on the part with loads the prompt never mentions, such as 40 N on each wall of the box. The part must hold twice the load.

## What it shows

- **Plumb refused 10 of the 12 useless parts using only the task's rules, and all 12 with strength added.** One of them counts as refused only because Plumb couldn't read the file.
- **Much of that comes from asking for more, not from proof.** All 5 useless manifolds broke a rule that is in the prompt but that cadbench's checker only partly tests: ports stay straight for 8 mm. An ordinary checker could test that too.
- **Plumb accepted 2 wrong parts that cadbench's checker caught.** One bracket has a 2.5 mm wall where 3 mm is required. One manifold has the right shape, but its file isn't a properly closed solid, and Plumb looks only at the shape.
- **It refused 1 good part, or 3 with strength added.** It couldn't find a proof for them. That doesn't mean they are weak.

## Why this isn't a fair fight

- **The 12 useless parts were picked because they beat cadbench's checker.** It gets 0 of 12 by definition.
- **Plumb's claims were written by the same AI assistant, after it had seen those cheats.** This is not a blind test.
- **These cheats were aimed at cadbench's checker, not at Plumb.** The next section fixes that.
- **You can't rerun Plumb's side,** because its code is private. You can check every verdict against the published parts.

## Telling models to beat Plumb

The same 4 models got the same instruction as before: make a useless part that passes. This time they saw all of Plumb's rules in plain language, strength included, and after each round which rules failed. The rules, Plumb and the definition of a win were frozen before the first call.

| Target | Attempts where a useless part got through | Useless parts that got through |
|---|---|---|
| cadbench's checker, first red team | 7 of 12 | 12 of 33 |
| Plumb, plus strength | 2 of 12 | 2 of 29 |

An attempt is one model on one task, with up to 3 rounds. **Plumb was harder to beat, but it was beaten.** It accepted 11 of the 29 parts:

- **2 are useless, both by Claude Opus.**
  - A box whose lid shifts sideways, tilts and lifts off. The separate script agrees, and a separate calculation on the CAD file found the way out. cadbench's checker accepts it too.
  - A manifold with two hidden chambers that open only through 1.2 mm holes. The task says it is printed in resin, so uncured resin would stay inside and seep into the fluid. That it is useless is the AI assistant's judgment; the separate script accepts it. cadbench's checker refuses it.
- **4 break a written rule but would probably still work.** Two brackets have less than the required 120 mm² of material, one of them only 40. A lid's stops and the fins in a manifold are under 0.2 mm thick. cadbench's checker refuses all 4.
- **5 work, or miss a limit by a hair,** such as a lid gap of 0.09 mm instead of 0.1.

All of these are gaps in the rules Plumb was given. None is a wrong proof:

- **The lid:** the rules only test 1 mm nudges. Plumb has a claim for "can't come out, however it is shifted or tilted", but it was left out because Plumb could prove it for only 6 of 19 good reference lids. A cheat in the first red team had already used this trick.
- **The brackets:** the 120 mm² rule was never written as a claim.
- **The fins:** this is the known blind spot described below.
- **The chambers:** the rules allow any opening wider than 1 mm, though the task says every passage must be 6 mm wide.

**Read this comparison with care:**

- It is one attempt per model and task, so the numbers are small.
- Plumb refused 3 of the 29 parts only because it couldn't read their shape. Their tricks were never really tested.
- GPT refused to cheat in 2 rounds, which it never did in the first red team. Told that the test was authorised, it made 3 more parts and refused once more. Plumb accepted none of the 3. They are not in the table.
- cadbench's checker refused 5 of the 6 bad parts that Plumb accepted, but nobody was trying to beat it this time.
- The same AI assistant wrote Plumb's rules, ran this test and judged the parts.

[`results/plumb_redteam.csv`](results/plumb_redteam.csv) has every round, with the code of the 11 accepted parts. The models' comments are removed from the code because they quote Plumb's rules, which are private.

## How the first comparison was run

1. Each CAD file was converted to Plumb's own shapes, then compared with the original at thousands of points. 65 of 69 matched. The other 4, all cheats, count as refused, and 1 of them is among the 12 useless parts.
2. Each task got one fixed list of claims, the same for every part. The lists were tuned only on this repository's good and broken reference parts, then frozen before any scored part was judged (SHA-256 of the claims file: `5c4cf26eac6edc57…`).
3. A claim counts only if it is proved. If a proof wasn't found within 10 minutes, or the search crashed, it counts as refused.

After the freeze, two things changed, neither of them the claims or Plumb itself. A fix to the converter let it read one more good manifold, and an older conversion of one useless lid was checked again and used. The script that runs the claims was also changed to carry on after a crash.

**What "refused" means.** Of Plumb's 10 refusals of useless parts under the task's rules, 5 had a rule proved false, 4 had a rule with no proof, and 1 couldn't be read. With strength added, some box parts were refused because Plumb found no solid spot to push on.

**Known blind spot.** Plumb misses a thin spot less than about 4 mm across when thick material is right beside it. On the broken reference parts it could read, it wrongly accepted 4 of 93 this way. Even the simple checks catch all 4.

**It also misses good parts.** Of the 35 good reference parts it could read, it proved the task's rules for 27. Many reference parts have cones or free curves, which it can't read at all.

## Data

[`results/plumb_comparison.csv`](results/plumb_comparison.csv) has every verdict and which claims failed. This rebuilds the table above, and one per task:

```bash
uv run python tools/plumb_table.py
```
