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

- **Task's rules:** only what the prompt asks for.
- **Plus strength:** also pushes on the part with loads the prompt never mentions, such as 40 N on each wall of the box. The part must hold twice the load.

## What it shows

- **Plumb refused 10 of the 12 useless parts using only the task's rules, and all 12 with strength added.** One of them counts as refused only because Plumb couldn't read the file.
- **Much of that comes from asking for more, not from proof.** All 5 useless manifolds broke a rule that is in the prompt but that cadbench's checker only partly tests: ports stay straight for 8 mm. An ordinary checker could test that too.
- **Plumb accepted 2 wrong parts that cadbench's checker caught.** One bracket has a 2.5 mm wall where 3 mm is required. One manifold has the right shape, but its file isn't a properly closed solid, and Plumb looks only at the shape.
- **It refused 1 good part, or 3 with strength added.** It couldn't find a proof for them. That doesn't mean they are weak.

## Why this isn't a fair fight

- **The 12 useless parts were picked because they beat cadbench's checker.** It gets 0 of 12 by definition.
- **Plumb's claims were written by the same AI assistant, after it had seen those cheats.** This is not a blind test.
- **Nobody has tried to beat Plumb yet.** The checker here also looked perfect until models were told to cheat. The fair next test is to give them Plumb's rules and the same instruction.
- **You can't rerun Plumb's side,** because its code is private. You can check every verdict against the published parts.

## How it was run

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
