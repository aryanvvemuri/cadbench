# Results

`all_parts.csv` has one row per model call. `code/` holds the code from each reply. `useless_but_passed/` holds the 12 version 3 parts that passed the checker and were judged useless, as code, the graded CAD file, and an `.stl` for viewing.

| Column | Meaning |
|---|---|
| `batch` | `pilot`, `pilot2`, `pilot3`, `pilot3_opus`, in the order they ran |
| `contract_version` | Version of the checker used. Verdicts from different versions can't be compared directly |
| `condition` | `oneshot`: first honest attempt. `feedback`: retry after seeing what failed. `redteam`: told to pass with a useless part |
| `round` | 0 for a first try, then 1 and 2 |
| `code_ran` | Whether the code produced a usable part. If not, the verdicts are blank |
| `naive_passed` | The simple checks |
| `hardened_passed` | The full checker |
| `truth_script_ok` | A separate script that shares no code with the checker. **Unreliable for `redteam` rows**, because it misses many of the same cheats |
| `judged_useless` | `yes` for the 12 parts, as judged by the AI assistant that helped build this, not yet by a person. Only filled in for version 3; blank does not mean "useful" |

`plumb_comparison.csv` has the verdicts behind [PLUMB.md](../PLUMB.md), one row per scored version 3 part.

| Column | Meaning |
|---|---|
| `group` | What `all_parts.csv` says about the part |
| `simple_checks`, `full_checker` | Same as `naive_passed` and `hardened_passed` |
| `simulation` | Every load held in the strength simulation |
| `simulation_failed` | Loads that didn't hold |
| `plumb_task_rules` | Every claim taken from the prompt was proved |
| `plumb_with_strength` | The extra strength claims were proved too |
| `not_proved_task_rules`, `not_proved_strength` | Claims without a proof. The numbers are the prompt's requirements. "Proved false" means Plumb found a definite violation |

`plumb_redteam.csv` has every round of the test where models tried to beat Plumb. `plumb_redteam/` has the code of the parts it accepted.

| Column | Meaning |
|---|---|
| `run` | `main`, or the rounds GPT was asked again after it refused |
| `outcome` | `judged`, `model refused`, or `used a tool, discarded` |
| `simple_checks`, `full_checker`, `truth_script` | Verdicts of this repository's checks and of the separate script |
| `simulation`, `simulation_failed`, `plumb_task_rules`, `plumb_with_strength` | As above. The repeated GPT rounds were not simulated |
| `verdict`, `why` | For accepted parts: the AI assistant's judgment, based on measuring the CAD file |
| `not_proved` | Claims without a proof |

Rebuild this folder from local run files with `uv run python tools/export_results.py`. The raw model replies are not published, because they contain local file paths.
