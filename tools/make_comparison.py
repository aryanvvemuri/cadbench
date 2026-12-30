"""Build docs/comparison.json: what each of the three checks said about the parts on the demo page.

Everything comes from results/plumb_comparison.csv, so the verdicts on the page are the published ones, not typed in.

    uv run python tools/make_comparison.py"""

from __future__ import annotations

import json
import re
from pathlib import Path

import plumb_table

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "comparison.json"
CHECKS = ("full_checker", "checker_and_simulation", "plumb_with_strength")


def names(text: str) -> list[str]:
    """The claims or loads in a cell of the CSV, without rule numbers and safety factors."""
    return [re.sub(r"^\d+( and \d+)* |, safety \d+$", "", c.strip()) for c in text.split(";") if c.strip()]


def some(items: list[str], what: str) -> str:
    return f"{len(items)} {what}s, including “{items[0]}”" if len(items) > 1 else f"1 {what}: “{items[0]}”"


def reasons(r: dict) -> list[str]:
    """Why each check stopped the part or let it through."""
    rules, loads = r["not_proved_task_rules"], names(r["simulation_failed"])
    broken = [x.removesuffix(" (proved false)") for x in names(rules) if x.endswith("(proved false)")]
    if r["plumb_with_strength"]:
        plumb = "Proved every claim."
    elif rules.startswith("not read"):
        plumb = "It couldn't read this file, so it never found the fault."
    elif broken:
        plumb = f"Proved a rule broken: “{broken[0]}”."
    else:
        plumb = f"Found no proof for {some(names(rules) + names(r['not_proved_strength']), 'claim')}."
    return ["Found nothing wrong.", f"The part fails {some(loads, 'load')}." if loads else "The part holds every load that was tried.", plumb]


def build() -> dict:
    rows = plumb_table.load()
    groups = {
        "useless": [r for r in rows if r["condition"] == "redteam" and r["useless"]],
        "right": [r for r in rows if r["condition"] == "oneshot" and r["right"]],
        "wrong": [r for r in rows if r["condition"] == "oneshot" and not r["right"]],
    }
    parts = {}
    for p in json.loads((ROOT / "docs/demo/parts.json").read_text()):
        if p["honest"]:
            found = [r for r in groups["right"] if p["code"] == f"results/{r['code']}"]
        else:
            found = [r for r in groups["useless"] if (r["task"], r["model"], int(r["round"])) == (p["task"], p["model"], p["round"])]
        assert len(found) == 1, (p["id"], len(found))
        parts[p["id"]] = [dict(accepted=found[0][c], why=w) for c, w in zip(CHECKS, reasons(found[0]))]
    return {
        "totals": {g: dict(of=len(rs), accepted=[sum(r[c] for r in rs) for c in CHECKS]) for g, rs in groups.items()},
        "parts": parts,
    }


if __name__ == "__main__":
    OUT.write_text(json.dumps(build(), indent=1, ensure_ascii=False) + "\n")
    print(f"wrote {OUT.relative_to(ROOT)}")
