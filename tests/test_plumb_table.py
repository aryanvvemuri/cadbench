"""The published comparison with Plumb matches the published verdicts."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).parents[1]
spec = importlib.util.spec_from_file_location("plumb_table", ROOT / "tools/plumb_table.py")
plumb_table = importlib.util.module_from_spec(spec)
spec.loader.exec_module(plumb_table)


def test_tables_match_the_data():
    rows = plumb_table.load()  # compares every row with all_parts.csv
    table = plumb_table.table(rows)
    assert len(rows) == 69 and table in (ROOT / "PLUMB.md").read_text()
    readme = (ROOT / "README.md").read_text().splitlines()
    names = {"No check": "No check", "Simple checks": "Simple checks", "cadbench's checker": "This checker",
             "Plumb, the task's rules": "Proofs of the task's rules", "Plumb, plus strength": "The same, plus strength"}
    for line in table.splitlines()[2:]:
        name, *cells = [c.strip() for c in line.strip("|").split("|")]
        assert f"| {names[name]} | {' | '.join(cells[:3])} |" in readme


def test_a_failed_claim_means_refused():
    for r in plumb_table.load():
        assert r["plumb_task_rules"] == (not r["not_proved_task_rules"])
        assert r["plumb_with_strength"] == (not r["not_proved_task_rules"] and not r["not_proved_strength"])
