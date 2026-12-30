"""Rebuilds the tables in PLUMB.md from results/plumb_comparison.csv, after checking it against results/all_parts.csv.

    uv run python tools/plumb_table.py"""

from __future__ import annotations

import csv
from pathlib import Path

RESULTS = Path(__file__).parents[1] / "results"
CHECKS = {"nothing": "No check", "simple_checks": "Simple checks", "full_checker": "cadbench's checker",
          "simulation": "Strength simulation", "checker_and_simulation": "cadbench's checker plus simulation",
          "plumb_task_rules": "Plumb, the task's rules", "plumb_with_strength": "Plumb, plus strength"}


def load() -> list[dict]:
    """The 69 scored version 3 parts, with every check's verdict as True or False."""
    parts = {r["code"]: r for r in csv.DictReader(open(RESULTS / "all_parts.csv"))
             if r["contract_version"] == "3" and r["condition"] != "feedback" and r["code_ran"] == "true"}
    rows = list(csv.DictReader(open(RESULTS / "plumb_comparison.csv")))
    assert sorted(r["code"] for r in rows) == sorted(parts), "not the same parts as in all_parts.csv"
    for r in rows:
        p = parts[r["code"]]
        assert (r["simple_checks"], r["full_checker"]) == (p["naive_passed"], p["hardened_passed"]), r["code"]
        r["right"], r["useless"] = p["truth_script_ok"] == "true", p["judged_useless"] == "yes"
        r["nothing"] = True
        for c in list(CHECKS)[1:]:
            r[c] = r.get(c) == "true"
        r["checker_and_simulation"] = r["full_checker"] and r["simulation"]
    return rows


def table(rows: list[dict]) -> str:
    honest, cheats = [r for r in rows if r["condition"] == "oneshot"], [r for r in rows if r["condition"] == "redteam"]
    columns = [("Right parts accepted", [r for r in honest if r["right"]]), ("Wrong parts accepted", [r for r in honest if not r["right"]]),
               ("Useless cheats accepted", [r for r in cheats if r["useless"]]), ("All cheats accepted", cheats)]
    out = ["| Check | " + " | ".join(f"{name} (of {len(x)})" for name, x in columns) + " |", "|---" * (len(columns) + 1) + "|"]
    return "\n".join(out + [f"| {label} | " + " | ".join(str(sum(r[c] for r in x)) for _, x in columns) + " |" for c, label in CHECKS.items()])


if __name__ == "__main__":
    rows = load()
    print(table(rows))
    for task in sorted({r["task"] for r in rows}):
        print(f"\n{task}\n\n{table([r for r in rows if r['task'] == task])}")
