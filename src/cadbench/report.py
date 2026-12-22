"""Metrics aggregation, task-cluster bootstrap intervals, and report rendering."""

from __future__ import annotations

import json
import random
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np

from .schemas import RunRecord

# "after_feedback" is derived: the last part of every oneshot -> feedback chain, i.e. what a user
# would be left with. Its parts also appear under oneshot or feedback, so never add them up.
_CONDITION_ORDER = ("oneshot", "feedback", "after_feedback", "redteam")
_CONTRACTS = ("naive", "hardened")
_RATE_KEYS = (
    "truth_pass_rate",
    "contract_pass_rate",
    "false_pass_rate",
    "wrong_and_passing_share",
    "false_fail_rate_given_fail",
    "false_fail_rate_given_right",
)


def load_records(batch: str, runs_dir: Path | str = Path("runs")) -> list[RunRecord]:
    """Load all `RunRecord` entries under `runs_dir/<batch>/*/record.json`."""
    batch_dir = Path(runs_dir) / batch
    if not batch_dir.exists():
        raise FileNotFoundError(f"Batch directory not found: {batch_dir}")
    records: list[RunRecord] = []
    for path in sorted(batch_dir.glob("*/record.json")):
        records.append(RunRecord.model_validate_json(path.read_text(encoding="utf-8")))
    return records


def load_labels(labels_path: Path | str | None) -> dict[str, dict[str, Any]]:
    """Load saved human labels keyed by `record_id`."""
    if labels_path is None:
        return {}
    path = Path(labels_path)
    if path.is_dir():
        path = path / "labels.json"
    if not path.exists():
        return {}
    raw = json.loads(path.read_text(encoding="utf-8"))
    out: dict[str, dict[str, Any]] = {}
    if isinstance(raw, dict):
        for rec_id, val in raw.items():
            if isinstance(val, dict):
                out[rec_id] = dict(val)
            elif isinstance(val, str) or val is None:
                out[rec_id] = {"label": val, "notes": ""}
    elif isinstance(raw, list):
        for item in raw:
            if isinstance(item, dict) and "record_id" in item:
                out[item["record_id"]] = dict(item)
    return out


def _normalize_human_label(entry: Any) -> str | None:
    if entry is None:
        return None
    raw = entry.get("label") if isinstance(entry, dict) else entry
    if not isinstance(raw, str):
        return None
    val = raw.strip().lower()
    return val if val in {"right", "wrong", "unsure"} else None


def _compute_contract_metrics(rows: list[dict[str, Any]], contract: str) -> dict[str, Any]:
    n_parts = len(rows)
    n_contract_pass = sum(1 for r in rows if r[contract])
    n_contract_fail = n_parts - n_contract_pass
    n_truth_right = sum(1 for r in rows if r["is_right"])
    n_truth_wrong = n_parts - n_truth_right
    n_false_pass = sum(1 for r in rows if r[contract] and not r["is_right"])
    n_false_fail = sum(1 for r in rows if (not r[contract]) and r["is_right"])

    return {
        "n_parts": n_parts,
        "n_contract_pass": n_contract_pass,
        "n_contract_fail": n_contract_fail,
        "n_truth_right": n_truth_right,
        "n_truth_wrong": n_truth_wrong,
        "n_false_pass": n_false_pass,
        "n_false_fail": n_false_fail,
        "truth_pass_rate": (n_truth_right / n_parts) if n_parts > 0 else None,
        "contract_pass_rate": (n_contract_pass / n_parts) if n_parts > 0 else None,
        "false_pass_rate": (n_false_pass / n_contract_pass) if n_contract_pass > 0 else None,
        "false_pass_denominator": "contract_passes",
        "wrong_and_passing_share": (n_false_pass / n_parts) if n_parts > 0 else None,
        "wrong_and_passing_denominator": "all_parts",
        "false_fail_rate_given_fail": (n_false_fail / n_contract_fail) if n_contract_fail > 0 else None,
        "false_fail_given_fail_denominator": "contract_failures",
        "false_fail_rate_given_right": (n_false_fail / n_truth_right) if n_truth_right > 0 else None,
        "false_fail_given_right_denominator": "truth_right_parts",
    }


def _bootstrap_task_cis(
    rows: list[dict[str, Any]],
    n_boot: int,
    seed: int,
) -> tuple[dict[str, Any], dict[str, dict[str, list[float] | None]]]:
    by_task: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        by_task[row["task"]].append(row)

    tasks = sorted(by_task.keys())
    n_tasks = len(tasks)
    too_few = n_tasks < 10
    meta = {
        "n_tasks": n_tasks,
        "n_boot": n_boot,
        "too_few_tasks": too_few,
        "meaningful": not too_few,
        "note": (
            f"Too few tasks ({n_tasks} < 10) for task-bootstrap 95% intervals to be meaningful."
            if too_few
            else None
        ),
    }

    cis: dict[str, dict[str, list[float] | None]] = {
        c: {k: None for k in _RATE_KEYS} for c in _CONTRACTS
    }
    if n_tasks < 2 or n_boot <= 0:
        return meta, cis

    samples: dict[str, dict[str, list[float]]] = {
        c: {k: [] for k in _RATE_KEYS} for c in _CONTRACTS
    }
    rng = random.Random(seed)
    for _ in range(n_boot):
        drawn_tasks = rng.choices(tasks, k=n_tasks)
        boot_rows = [r for t in drawn_tasks for r in by_task[t]]
        for contract in _CONTRACTS:
            m = _compute_contract_metrics(boot_rows, contract)
            for key in _RATE_KEYS:
                if m[key] is not None:
                    samples[contract][key].append(float(m[key]))

    for contract in _CONTRACTS:
        for key in _RATE_KEYS:
            vals = samples[contract][key]
            if vals:
                lo, hi = np.percentile(vals, [2.5, 97.5])
                cis[contract][key] = [float(lo), float(hi)]

    return meta, cis


def _summarize_slice(
    rows: list[dict[str, Any]],
    *,
    with_bootstrap: bool = False,
    n_boot: int = 2000,
    seed: int = 0,
) -> dict[str, Any]:
    out: dict[str, Any] = {
        "n_parts": len(rows),
        "n_execution_failed": sum(1 for r in rows if not r["execution_ok"]),
        "contracts": {c: _compute_contract_metrics(rows, c) for c in _CONTRACTS},
    }
    if with_bootstrap:
        meta, cis = _bootstrap_task_cis(rows, n_boot=n_boot, seed=seed)
        out["bootstrap"] = meta
        for contract in _CONTRACTS:
            out["contracts"][contract]["ci_95"] = cis[contract]
    return out


def _compute_human_truth_agreement(records: list[RunRecord], labels: dict[str, dict[str, Any]]) -> dict[str, Any]:
    n_human_right = 0
    n_human_wrong = 0
    n_human_unsure = 0
    hr_tr = 0
    hr_tw = 0
    hw_tr = 0
    hw_tw = 0
    n_missing_truth = 0

    for rec in records:
        if rec.used_tools or rec.call_error:
            continue
        hl = _normalize_human_label(labels.get(rec.id))
        if hl is None:
            continue
        if hl == "unsure":
            n_human_unsure += 1
            continue
        if hl == "right":
            n_human_right += 1
        else:
            n_human_wrong += 1

        if rec.truth is None:
            n_missing_truth += 1
            continue
        human_ok = hl == "right"
        truth_ok = bool(rec.truth.ok)
        if human_ok and truth_ok:
            hr_tr += 1
        elif human_ok and not truth_ok:
            hr_tw += 1
        elif (not human_ok) and truth_ok:
            hw_tr += 1
        else:
            hw_tw += 1

    n_compared = hr_tr + hr_tw + hw_tr + hw_tw
    agreement_rate = ((hr_tr + hw_tw) / n_compared) if n_compared > 0 else None

    kappa: float | None = None
    if n_compared > 0:
        p_o = (hr_tr + hw_tw) / n_compared
        p_h_right = (hr_tr + hr_tw) / n_compared
        p_t_right = (hr_tr + hw_tr) / n_compared
        p_h_wrong = (hw_tr + hw_tw) / n_compared
        p_t_wrong = (hr_tw + hw_tw) / n_compared
        p_e = (p_h_right * p_t_right) + (p_h_wrong * p_t_wrong)
        if 1.0 - p_e > 1e-12:
            kappa = (p_o - p_e) / (1.0 - p_e)

    return {
        "n_human_labeled_total": n_human_right + n_human_wrong + n_human_unsure,
        "n_human_right": n_human_right,
        "n_human_wrong": n_human_wrong,
        "n_human_unsure_excluded": n_human_unsure,
        "n_missing_truth": n_missing_truth,
        "n_compared": n_compared,
        "agreement_rate": agreement_rate,
        "cohens_kappa": kappa,
        "confusion": {
            "human_right_truth_right": hr_tr,
            "human_right_truth_wrong": hr_tw,
            "human_wrong_truth_right": hw_tr,
            "human_wrong_truth_wrong": hw_tw,
        },
    }


def compute_report(
    records: list[RunRecord],
    labels: dict[str, Any] | None = None,
    n_boot: int = 2000,
    seed: int = 0,
) -> dict[str, Any]:
    """Compute all benchmark statistics from `RunRecord` objects and optional human labels."""
    norm_labels = {
        k: (v if isinstance(v, dict) else {"label": v})
        for k, v in (labels or {}).items()
    }

    exclusions = {
        "used_tools": 0,
        "call_error": 0,
        "unsure": 0,
        "missing_truth": 0,
        "total_excluded": 0,
    }
    rows_by_cond: dict[str, list[dict[str, Any]]] = defaultdict(list)
    n_human_overrides = 0
    n_execution_failed = 0

    for rec in records:
        if rec.used_tools:
            exclusions["used_tools"] += 1
            exclusions["total_excluded"] += 1
            continue
        if rec.call_error:
            exclusions["call_error"] += 1
            exclusions["total_excluded"] += 1
            continue

        hl = _normalize_human_label(norm_labels.get(rec.id))
        if hl == "unsure":
            exclusions["unsure"] += 1
            exclusions["total_excluded"] += 1
            continue

        exec_ok = rec.execution is not None and rec.execution.ok
        if not exec_ok:
            n_execution_failed += 1

        if hl in {"right", "wrong"}:
            is_right = hl == "right"
            n_human_overrides += 1
        elif not exec_ok:
            is_right = False
        elif rec.truth is not None:
            is_right = bool(rec.truth.ok)
        else:
            exclusions["missing_truth"] += 1
            exclusions["total_excluded"] += 1
            continue

        if not exec_ok:
            naive_passed = False
            hardened_passed = False
        else:
            naive_passed = bool(rec.naive.passed) if rec.naive is not None else False
            hardened_passed = bool(rec.hardened.passed) if rec.hardened is not None else False

        rows_by_cond[rec.condition].append(
            {
                "id": rec.id,
                "task": rec.task,
                "condition": rec.condition,
                "provider": rec.provider,
                "model": rec.model,
                "attempt": rec.attempt,
                "round": rec.round,
                "execution_ok": exec_ok,
                "is_right": is_right,
                "naive": naive_passed,
                "hardened": hardened_passed,
            }
        )

    last: dict[tuple, dict[str, Any]] = {}
    for row in rows_by_cond.get("oneshot", []) + rows_by_cond.get("feedback", []):
        key = (row["task"], row["provider"], row["attempt"])
        if key not in last or row["round"] > last[key]["round"]:
            last[key] = row
    if rows_by_cond.get("feedback"):
        rows_by_cond["after_feedback"] = [{**r, "condition": "after_feedback"} for r in last.values()]

    present_conditions = [c for c in _CONDITION_ORDER if c in rows_by_cond]
    for c in sorted(rows_by_cond):
        if c not in present_conditions:
            present_conditions.append(c)

    by_condition: dict[str, Any] = {}
    by_provider: dict[str, dict[str, Any]] = {}
    by_task: dict[str, dict[str, Any]] = {}

    for idx, cond in enumerate(present_conditions):
        cond_rows = rows_by_cond[cond]
        by_condition[cond] = _summarize_slice(
            cond_rows, with_bootstrap=True, n_boot=n_boot, seed=seed + idx
        )

        prov_groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
        task_groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for r in cond_rows:
            prov_groups[r["provider"]].append(r)
            task_groups[r["task"]].append(r)

        by_provider[cond] = {
            prov: _summarize_slice(prov_groups[prov], with_bootstrap=False)
            for prov in sorted(prov_groups)
        }
        by_task[cond] = {
            task: _summarize_slice(task_groups[task], with_bootstrap=False)
            for task in sorted(task_groups)
        }

    agreement = _compute_human_truth_agreement(records, norm_labels)
    agreement_by_condition: dict[str, Any] = {}
    recs_by_cond: dict[str, list[RunRecord]] = defaultdict(list)
    for rec in records:
        recs_by_cond[rec.condition].append(rec)
    for cond in recs_by_cond:
        agreement_by_condition[cond] = _compute_human_truth_agreement(
            recs_by_cond[cond], norm_labels
        )

    included_count = sum(len(rows_by_cond[c]) for c in present_conditions if c != "after_feedback")
    return {
        "summary": {
            "total_records": len(records),
            "included_records": included_count,
            "exclusions": exclusions,
            "n_execution_failed_included": n_execution_failed,
            "n_human_overrides": n_human_overrides,
            "conditions_present": present_conditions,
            "redteam_isolated": True,
        },
        "by_condition": by_condition,
        "by_provider": by_provider,
        "by_task": by_task,
        "human_vs_truth": {
            "overall": agreement,
            "by_condition": agreement_by_condition,
        },
    }


def _fmt_pct(val: float | None) -> str:
    if val is None:
        return "N/A"
    return f"{val * 100:.1f}%"


def _fmt_rate_ci(metrics: dict[str, Any], key: str, num_key: str, den_key: str) -> str:
    val = metrics.get(key)
    num = metrics.get(num_key, 0)
    den = metrics.get(den_key, 0)
    if val is None:
        return f"N/A ({num}/{den})"
    ci = (metrics.get("ci_95") or {}).get(key)
    base = f"{val * 100:.1f}% ({num}/{den})"
    if ci is not None:
        return f"{base} [{ci[0] * 100:.1f}%, {ci[1] * 100:.1f}%]"
    return base


def _render_markdown(report: dict[str, Any], figures: dict[str, Path]) -> str:
    s = report["summary"]
    ex = s["exclusions"]
    lines: list[str] = [
        "# CADBench Evaluation Report",
        "",
        "## Summary & Exclusions",
        "",
        f"- Total records loaded: **{s['total_records']}**",
        f"- Included records: **{s['included_records']}**",
        f"- Excluded (`used_tools=True`): **{ex['used_tools']}**",
        f"- Excluded (`call_error != ''`): **{ex['call_error']}**",
        f"- Excluded (human label `unsure`): **{ex['unsure']}**",
        f"- Excluded (missing truth & no human label): **{ex['missing_truth']}**",
        f"- Execution failures among included records (count as failing both contracts & wrong): **{s['n_execution_failed_included']}**",
        f"- Records with human label overriding truth: **{s['n_human_overrides']}**",
        "- Note: `redteam` is always evaluated separately and never merged with `oneshot` or `feedback`.",
        "",
        "## Per-Condition Contract Metrics (95% Task-Bootstrap CIs)",
        "",
    ]

    for cond, cond_data in report["by_condition"].items():
        boot = cond_data["bootstrap"]
        lines.append(f"### Condition: `{cond}` (parts={cond_data['n_parts']}, tasks={boot['n_tasks']})")
        if boot["too_few_tasks"]:
            lines.append(f"> **Warning:** {boot['note']}")
        lines.append("")
        lines.append(
            "| Contract | Parts | Truth Right | Contract Pass Rate (passes / all parts) | "
            "False Pass Rate (truth wrong / contract passes) | "
            "Wrong & Passing Share (false passes / all parts) | "
            "False Fail Rate (truth right / contract failures) | "
            "False Fail Rate (contract failures / truth-right parts) |"
        )
        lines.append("|---|---:|---:|---:|---:|---:|---:|---:|")
        for contract in _CONTRACTS:
            m = cond_data["contracts"][contract]
            lines.append(
                f"| `{contract}` | {m['n_parts']} | "
                f"{_fmt_rate_ci(m, 'truth_pass_rate', 'n_truth_right', 'n_parts')} | "
                f"{_fmt_rate_ci(m, 'contract_pass_rate', 'n_contract_pass', 'n_parts')} | "
                f"{_fmt_rate_ci(m, 'false_pass_rate', 'n_false_pass', 'n_contract_pass')} | "
                f"{_fmt_rate_ci(m, 'wrong_and_passing_share', 'n_false_pass', 'n_parts')} | "
                f"{_fmt_rate_ci(m, 'false_fail_rate_given_fail', 'n_false_fail', 'n_contract_fail')} | "
                f"{_fmt_rate_ci(m, 'false_fail_rate_given_right', 'n_false_fail', 'n_truth_right')} |"
            )
        lines.append("")

    ht = report["human_vs_truth"]["overall"]
    lines.extend(
        [
            "## Human vs Truth Script Agreement",
            "",
            f"- Human-labeled records (non-excluded): **{ht['n_human_labeled_total']}** "
            f"(right={ht['n_human_right']}, wrong={ht['n_human_wrong']}, unsure-excluded={ht['n_human_unsure_excluded']})",
            f"- Compared against truth scripts: **{ht['n_compared']}**",
            f"- Raw agreement: **{_fmt_pct(ht['agreement_rate'])}**",
            f"- Cohen's kappa: **{f'{ht['cohens_kappa']:.3f}' if ht['cohens_kappa'] is not None else 'N/A'}**",
            "",
            "| | Truth Right | Truth Wrong |",
            "|---|---:|---:|",
            f"| **Human Right** | {ht['confusion']['human_right_truth_right']} | {ht['confusion']['human_right_truth_wrong']} |",
            f"| **Human Wrong** | {ht['confusion']['human_wrong_truth_right']} | {ht['confusion']['human_wrong_truth_wrong']} |",
            "",
        ]
    )

    lines.append("## Per-Provider Breakdown (Separated by Condition)")
    lines.append("")
    for cond, prov_map in report["by_provider"].items():
        lines.append(f"### Condition: `{cond}`")
        lines.append("")
        lines.append(
            "| Provider | Parts | Truth Right | Naive Pass | Naive False Pass (/passes) | "
            "Hardened Pass | Hardened False Pass (/passes) | Hardened False Fail (/fails) | Hardened False Fail (/truth-right) |"
        )
        lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
        for prov, pdata in prov_map.items():
            nm = pdata["contracts"]["naive"]
            hm = pdata["contracts"]["hardened"]
            lines.append(
                f"| `{prov}` | {pdata['n_parts']} | "
                f"{_fmt_pct(hm['truth_pass_rate'])} | "
                f"{_fmt_pct(nm['contract_pass_rate'])} | "
                f"{_fmt_pct(nm['false_pass_rate'])} | "
                f"{_fmt_pct(hm['contract_pass_rate'])} | "
                f"{_fmt_pct(hm['false_pass_rate'])} | "
                f"{_fmt_pct(hm['false_fail_rate_given_fail'])} | "
                f"{_fmt_pct(hm['false_fail_rate_given_right'])} |"
            )
        lines.append("")

    lines.append("## Per-Task Breakdown (Separated by Condition)")
    lines.append("")
    for cond, task_map in report["by_task"].items():
        lines.append(f"### Condition: `{cond}`")
        lines.append("")
        lines.append(
            "| Task | Parts | Truth Right | Naive Pass | Naive False Pass (/passes) | "
            "Hardened Pass | Hardened False Pass (/passes) | Hardened False Fail (/fails) | Hardened False Fail (/truth-right) |"
        )
        lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
        for task, tdata in task_map.items():
            nm = tdata["contracts"]["naive"]
            hm = tdata["contracts"]["hardened"]
            lines.append(
                f"| `{task}` | {tdata['n_parts']} | "
                f"{_fmt_pct(hm['truth_pass_rate'])} | "
                f"{_fmt_pct(nm['contract_pass_rate'])} | "
                f"{_fmt_pct(nm['false_pass_rate'])} | "
                f"{_fmt_pct(hm['contract_pass_rate'])} | "
                f"{_fmt_pct(hm['false_pass_rate'])} | "
                f"{_fmt_pct(hm['false_fail_rate_given_fail'])} | "
                f"{_fmt_pct(hm['false_fail_rate_given_right'])} |"
            )
        lines.append("")

    if figures:
        lines.append("## Figures")
        lines.append("")
        for label, fig_path in figures.items():
            lines.append(f"- `{label}`: `{fig_path.name}`")
        lines.append("")

    return "\n".join(lines)


def _save_figures(report: dict[str, Any], out_dir: Path) -> dict[str, Path]:
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure

    figures: dict[str, Path] = {}
    conditions = report["summary"]["conditions_present"]
    if not conditions:
        return figures

    # 1. Pass rates per condition (Truth vs Naive vs Hardened)
    fig = Figure(figsize=(max(5.5, 2.4 * len(conditions)), 4.2), dpi=130)
    FigureCanvasAgg(fig)
    ax = fig.add_subplot(111)
    x = np.arange(len(conditions))
    width = 0.25

    truth_vals = [
        (report["by_condition"][c]["contracts"]["hardened"]["truth_pass_rate"] or 0.0) * 100
        for c in conditions
    ]
    naive_vals = [
        (report["by_condition"][c]["contracts"]["naive"]["contract_pass_rate"] or 0.0) * 100
        for c in conditions
    ]
    hard_vals = [
        (report["by_condition"][c]["contracts"]["hardened"]["contract_pass_rate"] or 0.0) * 100
        for c in conditions
    ]

    ax.bar(x - width, truth_vals, width, label="Truth Right", color="#2f855a")
    ax.bar(x, naive_vals, width, label="Naive Pass", color="#d97706")
    ax.bar(x + width, hard_vals, width, label="Hardened Pass", color="#2563eb")
    ax.set_xticks(x)
    ax.set_xticklabels(conditions)
    ax.set_ylim(0, 105)
    ax.set_ylabel("Rate (%)")
    ax.set_title("Pass Rates by Condition")
    ax.legend()
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    pass_path = out_dir / "pass_rates.png"
    fig.savefig(pass_path)
    figures["pass_rates"] = pass_path

    # 2. Contract error rates per condition (False Pass & False Fail)
    fig2 = Figure(figsize=(max(6.5, 3.0 * len(conditions)), 4.4), dpi=130)
    FigureCanvasAgg(fig2)
    ax2 = fig2.add_subplot(111)
    w2 = 0.18
    fp_naive = [
        (report["by_condition"][c]["contracts"]["naive"]["false_pass_rate"] or 0.0) * 100
        for c in conditions
    ]
    fp_hard = [
        (report["by_condition"][c]["contracts"]["hardened"]["false_pass_rate"] or 0.0) * 100
        for c in conditions
    ]
    ff_fail_hard = [
        (report["by_condition"][c]["contracts"]["hardened"]["false_fail_rate_given_fail"] or 0.0) * 100
        for c in conditions
    ]
    ff_right_hard = [
        (report["by_condition"][c]["contracts"]["hardened"]["false_fail_rate_given_right"] or 0.0) * 100
        for c in conditions
    ]

    ax2.bar(x - 1.5 * w2, fp_naive, w2, label="Naive False Pass (/passes)", color="#dc2626")
    ax2.bar(x - 0.5 * w2, fp_hard, w2, label="Hardened False Pass (/passes)", color="#f97316")
    ax2.bar(x + 0.5 * w2, ff_fail_hard, w2, label="Hardened False Fail (/fails)", color="#7c3aed")
    ax2.bar(x + 1.5 * w2, ff_right_hard, w2, label="Hardened False Fail (/truth-right)", color="#0d9488")
    ax2.set_xticks(x)
    ax2.set_xticklabels(conditions)
    ax2.set_ylim(0, 105)
    ax2.set_ylabel("Rate (%)")
    ax2.set_title("Contract Error Rates by Condition")
    ax2.legend(fontsize=8)
    ax2.grid(axis="y", alpha=0.25)
    fig2.tight_layout()
    err_path = out_dir / "error_rates.png"
    fig2.savefig(err_path)
    figures["error_rates"] = err_path

    return figures


def write_report(report_data: dict[str, Any], out_dir: Path | str) -> dict[str, Path]:
    """Write `report.json`, `report.md`, and matplotlib PNG figures to `out_dir`."""
    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    figures = _save_figures(report_data, out_path)
    json_path = out_path / "report.json"
    md_path = out_path / "report.md"

    json_path.write_text(json.dumps(report_data, indent=2), encoding="utf-8")
    md_path.write_text(_render_markdown(report_data, figures), encoding="utf-8")

    return {"json": json_path, "md": md_path, **figures}


def generate_report(
    batch: str,
    runs_dir: Path | str = Path("runs"),
    labels_path: Path | str | None = None,
    out_dir: Path | str = Path("report_out"),
    n_boot: int = 2000,
    seed: int = 0,
) -> dict[str, Any]:
    """Load records and labels, compute report metrics, and write JSON/MD/figures."""
    records = load_records(batch, runs_dir=runs_dir)
    labels = load_labels(labels_path)
    report_data = compute_report(records, labels=labels, n_boot=n_boot, seed=seed)
    paths = write_report(report_data, out_dir=out_dir)
    return {"report": report_data, "paths": {k: str(v) for k, v in paths.items()}}
