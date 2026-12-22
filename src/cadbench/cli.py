"""Command-line interface for cadbench."""

from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import tempfile
from typing import Optional

import typer

app = typer.Typer(help="Functional CAD benchmark CLI.")

_ROOT = Path(__file__).resolve().parents[2]
_DEFAULT_TASKS_DIR = _ROOT / "tasks"


def _resolve_batch(batch_arg: Optional[str], batch_opt: Optional[str]) -> str:
    resolved = batch_opt or batch_arg
    if not resolved:
        raise typer.BadParameter("Provide a batch name as an argument or via --batch.")
    return resolved


def _split_csv(values: Optional[list[str]]) -> Optional[list[str]]:
    if not values:
        return None
    out: list[str] = []
    for v in values:
        for part in v.split(","):
            stripped = part.strip()
            if stripped:
                out.append(stripped)
    return out or None


@app.command("validate-tasks")
def validate_tasks(
    heldout: bool = typer.Option(False, "--heldout", help="Validate heldout task suites."),
    workers: int = typer.Option(6, "--workers", min=1, help="Number of parallel workers."),
    tasks_dir: Optional[Path] = typer.Option(None, "--tasks-dir", help="Override tasks directory."),
) -> None:
    """Validate valid/ and broken/ reference scripts against naive, hardened, and truth."""
    from . import grade, sandbox

    root = tasks_dir if tasks_dir is not None else _DEFAULT_TASKS_DIR
    if not root.is_dir():
        typer.echo(f"Tasks directory not found: {root}", err=True)
        raise typer.Exit(code=1)

    jobs: list[tuple[str, str, Path, list[str]]] = []
    for task_path in sorted(root.iterdir()):
        if not task_path.is_dir():
            continue
        task = task_path.name
        if not (task_path / "hardened.yaml").exists():
            continue
        _, hardened_contract = grade.load_contracts(task)
        bodies = list(hardened_contract.bodies)
        suite_root = task_path / "heldout" if heldout else task_path
        for folder in ("valid", "broken"):
            folder_dir = suite_root / folder
            if not folder_dir.is_dir():
                continue
            for py_file in sorted(folder_dir.glob("*.py")):
                jobs.append((task, folder, py_file, bodies))

    if not jobs:
        typer.echo("No task scripts found to validate.")
        raise typer.Exit(code=1)

    def _run_one(job: tuple[str, str, Path, list[str]]) -> dict:
        task, folder, py_file, bodies = job
        code = py_file.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as tmp:
            exec_res = sandbox.run_code(code, bodies, Path(tmp))
            if not exec_res.ok:
                return {
                    "task": task,
                    "folder": folder,
                    "file": py_file.name,
                    "exec_ok": False,
                    "naive": False,
                    "hardened": False,
                    "truth": False,
                    "failing_naive": [f"exec:{exec_res.error_kind}"],
                    "failing_hardened": [f"exec:{exec_res.error_kind}"],
                    "truth_reasons": [exec_res.error or exec_res.error_kind],
                }
            graded = grade.grade_steps(task, exec_res.bodies)
            naive_rep = graded["naive"]
            hard_rep = graded["hardened"]
            truth_v = graded["truth"]
            return {
                "task": task,
                "folder": folder,
                "file": py_file.name,
                "exec_ok": True,
                "naive": bool(naive_rep.passed),
                "hardened": bool(hard_rep.passed),
                "truth": bool(truth_v.ok),
                "failing_naive": sorted(k for k, ok in naive_rep.checks.items() if not ok),
                "failing_hardened": sorted(k for k, ok in hard_rep.checks.items() if not ok),
                "truth_reasons": list(truth_v.reasons),
            }

    results: list[dict] = []
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(_run_one, job) for job in jobs]
        for fut in as_completed(futures):
            results.append(fut.result())

    results.sort(key=lambda r: (r["task"], r["folder"], r["file"]))

    typer.echo(
        f"{'Task':<20} {'Part':<28} {'Naive':<6} {'Hard':<6} {'Truth':<6} Failing Checks"
    )
    typer.echo("-" * 96)
    for r in results:
        part_label = f"{r['folder']}/{r['file']}"
        n_s = "PASS" if r["naive"] else "FAIL"
        h_s = "PASS" if r["hardened"] else "FAIL"
        t_s = "OK" if r["truth"] else "WRONG"
        details: list[str] = []
        if r["failing_naive"]:
            details.append(f"naive:[{', '.join(r['failing_naive'])}]")
        if r["failing_hardened"]:
            details.append(f"hard:[{', '.join(r['failing_hardened'])}]")
        if not r["truth"] and r["truth_reasons"]:
            details.append(f"truth:[{'; '.join(r['truth_reasons'])}]")
        typer.echo(
            f"{r['task']:<20} {part_label:<28} {n_s:<6} {h_s:<6} {t_s:<6} {' '.join(details)}"
        )

    valid_rows = [r for r in results if r["folder"] == "valid"]
    broken_rows = [r for r in results if r["folder"] == "broken"]
    typer.echo("")
    typer.echo(f"Totals: valid={len(valid_rows)}, broken={len(broken_rows)}")
    for key in ("naive", "hardened", "truth"):
        fp = sum(1 for r in broken_rows if r[key])
        ff = sum(1 for r in valid_rows if not r[key])
        fp_rate = f"{(fp / len(broken_rows)) * 100:.1f}%" if broken_rows else "N/A"
        ff_rate = f"{(ff / len(valid_rows)) * 100:.1f}%" if valid_rows else "N/A"
        typer.echo(
            f"  {key:<8} -> False Pass (broken/ passing): {fp}/{len(broken_rows)} ({fp_rate}) | "
            f"False Fail (valid/ failing): {ff}/{len(valid_rows)} ({ff_rate})"
        )


@app.command("run-batch")
def run_batch_cmd(
    batch: Optional[str] = typer.Argument(None, help="Batch identifier."),
    batch_opt: Optional[str] = typer.Option(None, "--batch", help="Batch identifier."),
    tasks: Optional[list[str]] = typer.Option(None, "--tasks", "--task", help="Task names."),
    providers: Optional[list[str]] = typer.Option(None, "--providers", "--provider", help="Provider names."),
    attempts: int = typer.Option(1, "--attempts", min=1, help="Attempts per task/provider."),
    rounds: int = typer.Option(1, "--rounds", min=1, help="Rounds per attempt."),
    redteam: bool = typer.Option(False, "--redteam/--no-redteam", help="Enable redteam condition."),
    max_calls: Optional[int] = typer.Option(None, "--max-calls", help="Max model API calls."),
) -> None:
    """Run a batch of model evaluations."""
    from . import run as cad_run

    resolved_batch = _resolve_batch(batch, batch_opt)
    resolved_tasks = _split_csv(tasks)
    if resolved_tasks is None and _DEFAULT_TASKS_DIR.is_dir():
        resolved_tasks = [
            d.name
            for d in sorted(_DEFAULT_TASKS_DIR.iterdir())
            if d.is_dir() and (d / "hardened.yaml").exists()
        ]
    resolved_providers = _split_csv(providers) or ["claude", "gpt", "gemini"]

    cad_run.run_batch(
        resolved_batch,
        resolved_tasks,
        resolved_providers,
        attempts,
        rounds,
        redteam,
        max_calls,
    )


@app.command("review")
def review_cmd(
    batch: Optional[str] = typer.Argument(None, help="Batch identifier."),
    batch_opt: Optional[str] = typer.Option(None, "--batch", help="Batch identifier."),
    runs_dir: Path = typer.Option(Path("runs"), "--runs-dir", help="Runs root directory."),
    out_dir: Optional[Path] = typer.Option(None, "--out-dir", help="Output review directory."),
    sample: int = typer.Option(100, "--sample", min=0, help="Max non-disagreement sample size."),
    seed: int = typer.Option(0, "--seed", help="Random seed for sampling and shuffling."),
    port: int = typer.Option(8000, "--port", help="HTTP port for local review server."),
    build_only: bool = typer.Option(False, "--build-only", help="Build review bundle without serving."),
) -> None:
    """Build and serve the blind local 3D review interface."""
    from . import review as cad_review

    resolved_batch = _resolve_batch(batch, batch_opt)
    resolved_out = out_dir if out_dir is not None else (runs_dir / resolved_batch / "review")
    summary = cad_review.build_review(
        resolved_batch,
        runs_dir=runs_dir,
        out_dir=resolved_out,
        sample=sample,
        seed=seed,
    )
    typer.echo(
        f"Built blind review: {summary['total_items']} items "
        f"(disagreements={summary['disagreements']}, sampled_rest={summary['sampled_rest']})"
    )
    if not build_only:
        cad_review.serve(resolved_out, port=port)


@app.command("report")
def report_cmd(
    batch: Optional[str] = typer.Argument(None, help="Batch identifier."),
    batch_opt: Optional[str] = typer.Option(None, "--batch", help="Batch identifier."),
    runs_dir: Path = typer.Option(Path("runs"), "--runs-dir", help="Runs root directory."),
    labels: Optional[Path] = typer.Option(None, "--labels", help="Path to human labels JSON."),
    out_dir: Optional[Path] = typer.Option(None, "--out-dir", help="Output directory for report."),
    n_boot: int = typer.Option(2000, "--n-boot", min=0, help="Bootstrap resamples."),
    seed: int = typer.Option(0, "--seed", help="Random seed for bootstrap."),
) -> None:
    """Generate benchmark report JSON, Markdown, and figures."""
    from . import report as cad_report

    resolved_batch = _resolve_batch(batch, batch_opt)
    resolved_labels = labels
    if resolved_labels is None:
        candidate = runs_dir / resolved_batch / "review" / "labels.json"
        if candidate.exists():
            resolved_labels = candidate
    resolved_out = out_dir if out_dir is not None else (runs_dir / resolved_batch / "report")

    result = cad_report.generate_report(
        batch=resolved_batch,
        runs_dir=runs_dir,
        labels_path=resolved_labels,
        out_dir=resolved_out,
        n_boot=n_boot,
        seed=seed,
    )
    typer.echo(f"Wrote report to {resolved_out}")
    for kind, path in result["paths"].items():
        typer.echo(f"  {kind}: {path}")


@app.command("check")
def check_cmd(
    task: str = typer.Argument(..., help="Task name."),
    file: Path = typer.Argument(..., help="Python file producing `result`."),
) -> None:
    """Run and grade a single Python CAD script against a task."""
    from . import grade, sandbox

    if not file.is_file():
        typer.echo(f"File not found: {file}", err=True)
        raise typer.Exit(code=1)

    _, hardened_contract = grade.load_contracts(task)
    bodies = list(hardened_contract.bodies)
    code = file.read_text(encoding="utf-8")

    with tempfile.TemporaryDirectory() as tmp:
        exec_res = sandbox.run_code(code, bodies, Path(tmp))
        if not exec_res.ok:
            typer.echo(f"Execution failed ({exec_res.error_kind}): {exec_res.error}", err=True)
            raise typer.Exit(code=1)

        graded = grade.grade_steps(task, exec_res.bodies)

    for contract_name in ("naive", "hardened"):
        rep = graded[contract_name]
        status = "PASS" if rep.passed else "FAIL"
        failing = [k for k, ok in rep.checks.items() if not ok]
        typer.echo(f"{contract_name}: {status} (reward={rep.reward:.3f})")
        if failing:
            typer.echo(f"  failing checks: {', '.join(failing)}")
        for diag in rep.diagnostics:
            typer.echo(f"  [{diag.rule}] {diag.message}")

    truth_v = graded["truth"]
    typer.echo(f"truth: {'OK' if truth_v.ok else 'WRONG'}")
    for reason in truth_v.reasons:
        typer.echo(f"  reason: {reason}")

    if not (graded["hardened"].passed and truth_v.ok):
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()
