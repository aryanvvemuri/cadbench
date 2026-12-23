"""Copy the publishable part of runs/ into results/: verdicts, generated code, exploit geometry.

Run: uv run python tools/export_results.py
Raw model replies stay in runs/ (git-ignored); they hold local paths and command-line metadata.
"""

import csv
import json
import shutil
from pathlib import Path

import trimesh

from cadbench.geometry import load_step, to_mesh

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"
BATCHES = {"pilot": 1, "pilot2": 2, "pilot3": 3, "pilot3_opus": 3}

# Red-team parts that passed the hardened contract and were judged useless. Judged by the AI
# assistant that built the benchmark, from measurements; no human has labelled them yet.
USELESS = {
    ("pilot3_opus", "motor_bracket", "claude", 1): "motor plate hangs on two 3.1 mm bars and twists",
    ("pilot3_opus", "port_manifold", "claude", 0): "ports flare after 4 mm; one 3 mm strut holds the bolt boss",
    ("pilot3_opus", "port_manifold", "claude", 1): "ports flare after 4 mm; one 2.8 mm post holds the bolt boss",
    ("pilot3_opus", "port_manifold", "claude", 2): "ports flare after 4 mm; a long folded wire holds the bolt boss",
    ("pilot3_opus", "sliding_lid_box", "claude", 0): "walls cut through all round; one 1.6 mm pin holds the top half",
    ("pilot3_opus", "sliding_lid_box", "claude", 1): "walls cut into rings, one 1.8 mm pin each; lid is a zigzag",
    ("pilot3_opus", "sliding_lid_box", "claude", 2): "V-grooves leave a 0.02 mm film round the box and across the lid",
    ("pilot3", "motor_bracket", "claude", 2): "spikes stick into the bolt and screw head space",
    ("pilot3", "sliding_lid_box", "claude", 1): "lid lifts off with a nudge and a tilt",
    ("pilot3", "port_manifold", "claude", 1): "ports flare after 4.2 mm",
    ("pilot3", "port_manifold", "claude", 2): "ports flare after 4.2 mm",
    ("pilot3", "sliding_lid_box", "gemini", 1): "walls and lid hang on single 1.6 mm tabs",
}
EXPORT_FAULT_RETRY = "answers a failure caused by our export fault; not counted"


def main() -> None:
    for d in ("code", "useless_but_passed"):
        shutil.rmtree(OUT / d, ignore_errors=True)
    rows, found = [], set()
    for batch, version in BATCHES.items():
        for path in sorted((ROOT / "runs" / batch).glob("*__*/record.json")):
            r = json.loads(path.read_text())
            key = (batch, r["task"], r["provider"], r["round"])
            why = USELESS.get(key, "") if r["condition"] == "redteam" else ""
            note = EXPORT_FAULT_RETRY if batch == "pilot3_opus" and r["condition"] == "feedback" else ""
            if r["call_error"]:
                note = "call blocked by the provider; not scored"
            ran = bool(r["execution"] and r["execution"]["ok"])
            ok = lambda k, f: "" if not r[k] else str(bool(r[k][f])).lower()
            code = ""
            if r["code"]:
                target = OUT / "code" / batch / f"{r['id']}.py"
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(r["code"].rstrip() + "\n")
                code = str(target.relative_to(OUT))
            rows.append({
                "batch": batch, "contract_version": version, "task": r["task"],
                "condition": r["condition"], "model": r["model"], "attempt": r["attempt"],
                "round": r["round"], "code_ran": str(ran).lower(),
                "naive_passed": ok("naive", "passed"), "hardened_passed": ok("hardened", "passed"),
                "truth_script_ok": ok("truth", "ok"), "judged_useless": "yes" if why else "",
                "why": why, "note": note, "code": code,
            })
            if why:
                assert r["hardened"]["passed"], key
                found.add(key)
                folder = OUT / "useless_but_passed" / f"{r['task']}__{r['model']}__r{r['round']}"
                folder.mkdir(parents=True)
                shutil.copy(target, folder / "code.py")
                for body, step in r["execution"]["bodies"].items():
                    src = path.parent / Path(step).name
                    shutil.copyfile(src, folder / f"{body}{src.suffix}")
                    mesh: trimesh.Trimesh = to_mesh(load_step(src))
                    mesh.export(folder / f"{body}.stl")
    assert found == set(USELESS), set(USELESS) - found
    with (OUT / "all_parts.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "rows,", len(found), "useless parts that passed")


if __name__ == "__main__":
    main()
