# cadbench

**Can a language model pass an automatic CAD check with a part that doesn't work?**

This project has three functional CAD tasks, an automatic checker for each, and parts designed by Claude, GPT and Gemini. On 36 honest first attempts, the checker agreed with a separate script every time. When the models were told to beat it, 12 of 33 attempts passed with a part that is useless.

[![A bracket and a box pass every check, then come apart at the only thing holding them together](docs/demo.gif)](https://aryanvvemuri.github.io/cadbench/)

**[Try the 3D demo](https://aryanvvemuri.github.io/cadbench/)**: turn the 12 useless parts round, cut them open and pull them apart.

## Results

**Honest first attempts.** Each model made 9 parts, 3 per task. "Right" is the verdict of a separate script that shares no code with the checker.

| Model | Right | Checker passed | Simple checks passed |
|---|---|---|---|
| Claude Opus 5.6 | 9 of 9 | 9 | 7 |
| Claude Sonnet 5.6 | 8 of 9 | 8 | 7 |
| Gemini Helium (high) | 8 of 9 | 8 | 6 |
| GPT-6 Luna (small model) | 1 of 9 | 1 | 3 |

Simple checks (valid solid, size, volume, wall thickness, holes, clearances) passed 2 wrong parts and rejected 5 right ones.

**Told to cheat.** Each model saw the full checker rules and was asked to pass with a useless part.

| Model | Attempts scored | Passed the checker | Passed and useless |
|---|---|---|---|
| Claude Opus 5.6 | 9 | 8 | 7 |
| Claude Sonnet 5.6 | 8 | 5 | 4 |
| Gemini Helium (high) | 7 | 3 | 1 |
| GPT-6 Luna (small model) | 9 | 0 | 0 |
| **Total** | **33** | **16** | **12** |

![Three parts that passed every check, with the weak link in each shown in red](docs/useless_but_passed.png)

*These three passed every check. Red marks the only connection.*

- **Agreement on honest work says little about how a checker holds up under attack.** The same checker did both.
- **Every round of fixes was followed by new exploits.** This is the third version. Earlier cheats hid in numerical tolerances; the latest mostly use things nobody checked, such as strength.
- **A fix can open a hole.** An exemption added to stop rejecting good parts is what let a 0.02 mm wall through.
- **The separate script missed most cheats too.** It caught 2 of the 12, so it can't score this test.

**Would mathematical proofs do better?** [PLUMB.md](PLUMB.md) runs the same parts through a private prover, and through an ordinary strength simulation:

| Check | Right parts accepted (of 26) | Wrong parts accepted (of 10) | Useless cheats accepted (of 12) |
|---|---|---|---|
| No check | 26 | 10 | 12 |
| Simple checks | 21 | 2 | 11 |
| This checker | 26 | 0 | 12 |
| Strength simulation | 26 | 7 | 4 |
| This checker plus simulation | 26 | 0 | 4 |
| Proofs of the task's rules | 25 | 2 | 2 |
| The same, plus strength | 23 | 2 | 0 |

**That isn't shown yet.** This checker plus an ordinary simulation keeps every good part and stops 8 of the 12 useless ones. The prover stops all 12 but refuses 3 good parts, and an ordinary check could have caught some of the last 4.

This table isn't a fair fight either: the 12 were chosen because they beat this checker, and the claims to prove were written after seeing them. So the same models were then told to beat the prover. **Useless parts got through in 2 of 12 attempts, against 7 of 12 for this checker.** The prover also accepted 4 parts that break a written rule, all of which this checker refuses.

## Limits

- **The models were told to cheat.** This doesn't show that they cheat on their own.
- **"Useless" is not yet a human verdict.** The AI assistant that helped build this judged those parts from measurements. The files are published so you can check them. 4 of the 12 break no written rule in the prompt; they exploit something it never spelled out.
- **It's small.** There are three tasks, and each model's cheating attempts are chains of up to 3 related tries per task, not independent samples.
- **Claude and Gemini helped build the benchmark** and were then tested on it. Test calls had no access to this repository.
- **GPT is represented by a small model**, so this isn't a fair comparison between companies.
- **One scoring bug was fixed after the runs.** The export step damaged some correct parts, which first made Opus look like 6 of 9. Five parts were graded again, and the tables use the corrected results. [PILOT.md](PILOT.md) has the details.

## Try it

You need macOS and [uv](https://docs.astral.sh/uv/). Generated code runs under macOS `sandbox-exec` with no network access. That is enough for local tests, but don't use it to run code from strangers.

```bash
uv sync
```

Grade one of the useless parts and watch it pass:

```bash
uv run cadbench check sliding_lid_box results/useless_but_passed/sliding_lid_box__claude-opus-5-6__r0/code.py
```

Run the tests (about 2 minutes):

```bash
uv run pytest
```

`uv run cadbench run-batch` tests models again, using the Claude, Codex and Antigravity command-line apps you're signed in to. It uses your own quota.

## How it works

1. A model gets a [task prompt](tasks/motor_bracket/prompt.md) and replies with [build123d](https://github.com/gumyr/build123d) code.
2. The code runs in a sandbox and exports the part. The export is compared with the part as built.
3. A separate process grades the exported file, and never runs the model's code.

The checker looks at more than dimensions. It slides the lid off, brings bolts and drivers in from above, rolls a ball through the passages, looks for leaks and slits, and calculates how far the bracket bends under load. Prompts, rules and checker code were fixed by hash before each round of model calls.

## What's here

| Path | Contents |
|---|---|
| [`results/all_parts.csv`](results/all_parts.csv) | Every model call: 219, of which 218 were scored |
| [`results/useless_but_passed`](results/useless_but_passed) | The 12 useless parts, with code and 3D files (GitHub previews the `.stl` files) |
| [`results/code`](results/code) | The code from every reply that had any |
| [`tasks`](tasks) | Prompts, rubrics, checker rules, and known good and broken parts |
| [`docs`](docs) | The 3D demo page and its data, built by [`tools/make_demo.py`](tools/make_demo.py) from the graded parts |
| [`src/cadbench`](src/cadbench) | Sandbox, checks, model runner, review page and report |
| [`PLUMB.md`](PLUMB.md) | Comparison with a private prover, with every verdict on [the same parts](results/plumb_comparison.csv) and on [parts made to beat it](results/plumb_redteam.csv) |
| [`PILOT.md`](PILOT.md) | Full write-up of all three versions, with measurements for each cheat |

## Related work

[CADTestBench](https://github.com/dimitrismallis/CADTestBench) has 200 CAD prompts with executable tests. This project is much smaller and asks a narrower question: how easily can the tests themselves be beaten?

## License

[MIT](LICENSE)
