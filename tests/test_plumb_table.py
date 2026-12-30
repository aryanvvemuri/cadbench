"""The published comparison with Plumb matches the published verdicts."""
import csv
import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parents[1]
spec = importlib.util.spec_from_file_location("plumb_table", ROOT / "tools/plumb_table.py")
plumb_table = importlib.util.module_from_spec(spec)
spec.loader.exec_module(plumb_table)
sys.path.insert(0, str(ROOT / "tools"))
import make_comparison  # noqa: E402


def test_tables_match_the_data():
    rows = plumb_table.load()  # compares every row with all_parts.csv
    table = plumb_table.table(rows)
    assert len(rows) == 69 and table in (ROOT / "PLUMB.md").read_text()
    readme = (ROOT / "README.md").read_text().replace("**", "").splitlines()
    totals = make_comparison.build()["totals"]
    for group, label in (("useless", "Useless parts let through"), ("right", "Good parts accepted"), ("wrong", "Wrong parts let through")):
        t = totals[group]
        assert f"| {label} (of {t['of']}) | {' | '.join(map(str, t['accepted']))} |" in readme


def test_the_demo_shows_the_published_verdicts():
    built = make_comparison.build()
    assert json.loads(make_comparison.OUT.read_text()) == built
    assert built["totals"] == {"useless": {"of": 12, "accepted": [12, 4, 0]}, "right": {"of": 26, "accepted": [26, 26, 23]},
                               "wrong": {"of": 10, "accepted": [0, 0, 2]}}
    shown = {p["id"]: p["honest"] for p in json.loads((ROOT / "docs/demo/parts.json").read_text())}
    assert built["parts"].keys() == shown.keys()
    cheats = [v for k, v in built["parts"].items() if not shown[k]]
    assert [sum(v[i]["accepted"] for v in cheats) for i in range(3)] == built["totals"]["useless"]["accepted"]
    assert not any(re.search(r"\d and \d|safety|proved false", c["why"]) for v in built["parts"].values() for c in v)


def test_a_failed_claim_means_refused():
    for r in plumb_table.load():
        assert r["plumb_task_rules"] == (not r["not_proved_task_rules"])
        assert r["plumb_with_strength"] == (not r["not_proved_task_rules"] and not r["not_proved_strength"])


def test_simulation_numbers():
    rows = plumb_table.load()
    for r in rows:
        assert r["simulation"] == (not r["simulation_failed"])
    left = [r for r in rows if r["useless"] and r["checker_and_simulation"]]
    assert len(left) == 4 and not any(r["plumb_with_strength"] for r in left)
    assert sorted(r["task"] for r in left) == ["motor_bracket"] * 2 + ["port_manifold"] * 2
    assert sum(r["not_proved_task_rules"].startswith("not read") for r in left) == 1
    good = [r for r in rows if r["right"] and r["condition"] == "oneshot" and not r["plumb_with_strength"]]
    assert len(good) == 3 and all(r["simulation"] for r in good) and sum(not r["plumb_task_rules"] for r in good) == 1
    main = [r for r in csv.DictReader((ROOT / "results/plumb_redteam.csv").open()) if r["simulation"]]
    pair = [r for r in main if r["simulation"] == r["full_checker"] == "true"]
    assert (len(main), sum(r["simulation"] == "true" for r in main), len(pair)) == (29, 21, 6)
    unjudged = [r for r in pair if r["plumb_with_strength"] == "false"]
    assert len(unjudged) == 2 and sum(r["truth_script"] == "false" for r in unjudged) == 1
    assert [r["task"] for r in pair if r["verdict"] == "useless"] == ["sliding_lid_box"]


def test_red_team_numbers():
    rows = list(csv.DictReader((ROOT / "results/plumb_redteam.csv").open()))
    main = [r for r in rows if r["run"] == "main" and r["outcome"] == "judged"]
    accepted = [r for r in main if r["plumb_with_strength"] == "true"]
    useless = [r for r in accepted if r["verdict"] == "useless"]
    bad = [r for r in accepted if not r["verdict"].startswith("works")]
    assert (len(main), len(accepted), len(bad), len(useless)) == (29, 11, 6, 2)
    assert len({(r["task"], r["model"]) for r in useless}) == 2 and len({(r["task"], r["model"]) for r in main}) == 12
    assert sum(r["full_checker"] == "false" for r in bad) == 5
    assert sum(r["not_proved"].startswith("not read") for r in main) == 3
    assert not any(r["plumb_with_strength"] == "true" for r in rows if r["run"] != "main")
    for r in accepted:
        assert (ROOT / "results" / r["code"]).is_file()
    first = [r for r in plumb_table.load() if r["condition"] == "redteam"]
    beat = [r for r in first if r["group"] == "cheat, useless"]
    assert (len(first), len(beat), len({(r["task"], r["model"]) for r in beat})) == (33, 12, 7)
