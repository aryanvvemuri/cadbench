"""Record contract and checker hashes. Run: uv run python tasks/freeze.py "note"  (or --check)"""
import hashlib, json, sys
from pathlib import Path

from cadbench.grade import contract_sha256

R = Path(__file__).resolve().parents[1]
F = R / "tasks/FROZEN.json"
TASKS = ("motor_bracket", "sliding_lid_box", "port_manifold")
FILES = ("src/cadbench/checks/hardened.py", "src/cadbench/checks/naive.py", "src/cadbench/geometry.py",
         "src/cadbench/schemas.py")
sha = lambda p: hashlib.sha256((R / p).read_bytes()).hexdigest()
now = {
    "contracts": {t: contract_sha256(t) for t in TASKS},
    "prompts": {t: sha(f"tasks/{t}/prompt.md") for t in TASKS},
    "rubrics": {t: sha(f"tasks/{t}/rubric.md") for t in TASKS},
    "checker": {f: sha(f) for f in FILES},
}
old = json.loads(F.read_text())
if sys.argv[1] == "--check":
    bad = [k for g in now for k in now[g] if old.get(g, {}).get(k) != now[g][k]]
    print("unchanged since freeze" if not bad else f"CHANGED: {bad}")
    sys.exit(bool(bad))
F.write_text(json.dumps({"note": sys.argv[1], **now, "previous": old}, indent=2) + "\n")
print("frozen")
