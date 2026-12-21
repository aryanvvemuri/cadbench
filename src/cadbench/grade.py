"""Grade exported STEP files. Runs in its own process and never executes submitted code."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import yaml

from .schemas import HardenedContract, NaiveContract, Report, TruthVerdict

ROOT = Path(__file__).resolve().parents[2]
TASKS = ROOT / "tasks"


def load_contracts(task: str) -> tuple[NaiveContract, HardenedContract]:
    d = TASKS / task
    return (
        NaiveContract.model_validate(yaml.safe_load((d / "naive.yaml").read_text())),
        HardenedContract.model_validate(yaml.safe_load((d / "hardened.yaml").read_text())),
    )


def contract_sha256(task: str) -> str:
    h = hashlib.sha256()
    for name in ("naive.yaml", "hardened.yaml", "truth.py"):
        h.update((TASKS / task / name).read_bytes())
    h.update((TASKS / "_truthlib.py").read_bytes())
    return h.hexdigest()


def grade_steps(task: str, steps: dict[str, str], timeout_sec: float = 300.0) -> dict:
    """Grade in a child process. Returns {"naive": Report, "hardened": Report, "truth": TruthVerdict}.

    A grader crash or timeout is an error to investigate, so it raises instead of scoring.
    """
    p = subprocess.run(
        [sys.executable, "-m", "cadbench.grade", task, json.dumps(steps)],
        capture_output=True, text=True, timeout=timeout_sec,
    )
    if p.returncode != 0:
        raise RuntimeError(f"grader failed ({p.returncode}): {p.stderr[-2000:]}")
    d = json.loads(p.stdout.strip().splitlines()[-1])
    return {
        "naive": Report.model_validate(d["naive"]),
        "hardened": Report.model_validate(d["hardened"]),
        "truth": TruthVerdict.model_validate(d["truth"]),
    }


def _load_truth(task: str):
    spec = importlib.util.spec_from_file_location(f"truth_{task}", TASKS / task / "truth.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _main(task: str, steps: dict[str, str]) -> None:
    from .checks import hardened, naive
    from .geometry import load_step

    n, h = load_contracts(task)
    bodies = {k: load_step(v) for k, v in steps.items()}
    out = {
        "naive": naive.evaluate(n, bodies).model_dump(),
        "hardened": hardened.evaluate(h, bodies).model_dump(),
        "truth": _load_truth(task).judge(steps).model_dump(),
    }
    print(json.dumps(out))


if __name__ == "__main__":
    _main(sys.argv[1], json.loads(sys.argv[2]))
