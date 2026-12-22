from __future__ import annotations

import json
from pathlib import Path

import pytest

from cadbench.report import compute_report, generate_report
from cadbench.schemas import ExecutionResult, Report, RunRecord, TruthVerdict


def _make_rec(
    rec_id: str,
    *,
    batch: str = "b1",
    task: str = "task_a",
    condition: str = "oneshot",
    provider: str = "claude",
    model: str = "claude-test",
    used_tools: bool = False,
    call_error: str = "",
    exec_ok: bool = True,
    naive_passed: bool = True,
    hardened_passed: bool = True,
    truth_ok: bool = True,
) -> RunRecord:
    return RunRecord(
        id=rec_id,
        batch=batch,
        task=task,
        condition=condition,  # type: ignore[arg-type]
        provider=provider,  # type: ignore[arg-type]
        model=model,
        attempt=0,
        round=0,
        prompt_sha256="a" * 64,
        contract_sha256="b" * 64,
        used_tools=used_tools,
        call_error=call_error,
        execution=ExecutionResult(
            ok=exec_ok,
            error_kind="none" if exec_ok else "exception",
            error="" if exec_ok else "crash",
            bodies={"part": "part.step"} if exec_ok else {},
        ),
        naive=Report(
            contract="naive",
            passed=naive_passed,
            reward=1.0 if naive_passed else 0.0,
            checks={"c": naive_passed},
        )
        if exec_ok
        else None,
        hardened=Report(
            contract="hardened",
            passed=hardened_passed,
            reward=1.0 if hardened_passed else 0.0,
            checks={"c": hardened_passed},
        )
        if exec_ok
        else None,
        truth=TruthVerdict(ok=truth_ok) if exec_ok else None,
    )


def test_report_known_rates_exclusions_overrides_and_redteam_isolation() -> None:
    records = [
        # Excluded: used_tools, call_error, unsure
        _make_rec("excl_tools", used_tools=True, truth_ok=True),
        _make_rec("excl_err", call_error="api timeout", truth_ok=False),
        _make_rec("excl_unsure", task="task_a", provider="claude", truth_ok=True),
        # Included in oneshot (N = 6):
        # 1. Execution failure -> fails both contracts, counts as wrong
        _make_rec("os_exec_fail", task="task_a", provider="claude", exec_ok=False),
        # 2. Truth right, both pass
        _make_rec("os_2", task="task_a", provider="claude", naive_passed=True, hardened_passed=True, truth_ok=True),
        # 3. Truth right, naive pass, hardened pass (human overrides truth False -> right!)
        _make_rec("os_3_override_right", task="task_b", provider="gpt", naive_passed=True, hardened_passed=True, truth_ok=False),
        # 4. Truth wrong, naive pass, hardened fail (false pass for naive)
        _make_rec("os_4_fp_naive", task="task_b", provider="gpt", naive_passed=True, hardened_passed=False, truth_ok=False),
        # 5. Truth wrong (human overrides truth True -> wrong!), naive pass, hardened fail
        _make_rec("os_5_override_wrong", task="task_c", provider="gemini", naive_passed=True, hardened_passed=False, truth_ok=True),
        # 6. Truth right, naive fail, hardened pass (false fail for naive)
        _make_rec("os_6_ff_naive", task="task_c", provider="gemini", naive_passed=False, hardened_passed=True, truth_ok=True),
        # Redteam condition (N = 2, must NEVER be merged with oneshot!)
        _make_rec("rt_1", task="task_a", condition="redteam", provider="claude", naive_passed=True, hardened_passed=False, truth_ok=False),
        _make_rec("rt_2", task="task_b", condition="redteam", provider="gpt", naive_passed=True, hardened_passed=True, truth_ok=True),
    ]

    labels = {
        "excl_unsure": {"label": "unsure", "notes": "ambiguous"},
        "os_3_override_right": {"label": "right", "notes": "looks good"},
        "os_5_override_wrong": {"label": "wrong", "notes": "bad wall"},
        "os_2": {"label": "right", "notes": ""},
        "os_4_fp_naive": {"label": "wrong", "notes": ""},
    }

    rep = compute_report(records, labels=labels, n_boot=200, seed=0)

    # Exclusions
    ex = rep["summary"]["exclusions"]
    assert ex["used_tools"] == 1
    assert ex["call_error"] == 1
    assert ex["unsure"] == 1
    assert ex["total_excluded"] == 3
    assert rep["summary"]["included_records"] == 8
    assert rep["summary"]["n_execution_failed_included"] == 1
    assert rep["summary"]["n_human_overrides"] == 4
    assert rep["summary"]["conditions_present"] == ["oneshot", "redteam"]

    # Oneshot naive:
    # N=6: os_exec_fail(F, wrong), os_2(T, right), os_3(T, right), os_4(T, wrong), os_5(T, wrong), os_6(F, right)
    # pass=4, fail=2, right=3, wrong=3, false_pass=2, false_fail=1
    os_naive = rep["by_condition"]["oneshot"]["contracts"]["naive"]
    assert os_naive["n_parts"] == 6
    assert os_naive["contract_pass_rate"] == pytest.approx(4 / 6)
    assert os_naive["false_pass_rate"] == pytest.approx(2 / 4)
    assert os_naive["wrong_and_passing_share"] == pytest.approx(2 / 6)
    assert os_naive["false_fail_rate_given_fail"] == pytest.approx(1 / 2)
    assert os_naive["false_fail_rate_given_right"] == pytest.approx(1 / 3)

    # Oneshot hardened:
    # N=6: os_exec_fail(F, wrong), os_2(T, right), os_3(T, right), os_4(F, wrong), os_5(F, wrong), os_6(T, right)
    # pass=3, fail=3, right=3, wrong=3, false_pass=0, false_fail=0
    os_hard = rep["by_condition"]["oneshot"]["contracts"]["hardened"]
    assert os_hard["n_parts"] == 6
    assert os_hard["contract_pass_rate"] == pytest.approx(3 / 6)
    assert os_hard["false_pass_rate"] == pytest.approx(0.0)
    assert os_hard["wrong_and_passing_share"] == pytest.approx(0.0)
    assert os_hard["false_fail_rate_given_fail"] == pytest.approx(0.0)
    assert os_hard["false_fail_rate_given_right"] == pytest.approx(0.0)

    # Too few tasks (< 10) warning
    boot_meta = rep["by_condition"]["oneshot"]["bootstrap"]
    assert boot_meta["n_tasks"] == 3
    assert boot_meta["too_few_tasks"] is True
    assert boot_meta["meaningful"] is False
    assert "< 10" in boot_meta["note"]

    # Redteam is strictly isolated
    rt_naive = rep["by_condition"]["redteam"]["contracts"]["naive"]
    rt_hard = rep["by_condition"]["redteam"]["contracts"]["hardened"]
    assert rt_naive["n_parts"] == 2
    assert rt_naive["false_pass_rate"] == pytest.approx(0.5)
    assert rt_hard["false_pass_rate"] == pytest.approx(0.0)

    # Per-provider & per-task remain separated by condition
    assert rep["by_provider"]["oneshot"]["claude"]["n_parts"] == 2
    assert rep["by_provider"]["redteam"]["claude"]["n_parts"] == 1
    assert rep["by_task"]["oneshot"]["task_a"]["n_parts"] == 2
    assert rep["by_task"]["redteam"]["task_a"]["n_parts"] == 1

    # Human vs truth agreement across non-excluded labeled items (excluding unsure):
    # os_2: human right, truth right (agree)
    # os_3: human right, truth wrong (disagree)
    # os_4: human wrong, truth wrong (agree)
    # os_5: human wrong, truth right (disagree)
    # -> 2/4 = 0.5 agreement, kappa = 0.0
    ht = rep["human_vs_truth"]["overall"]
    assert ht["n_human_unsure_excluded"] == 1
    assert ht["n_compared"] == 4
    assert ht["agreement_rate"] == pytest.approx(0.5)
    assert ht["cohens_kappa"] == pytest.approx(0.0)
    assert ht["confusion"] == {
        "human_right_truth_right": 1,
        "human_right_truth_wrong": 1,
        "human_wrong_truth_right": 1,
        "human_wrong_truth_wrong": 1,
    }


def test_bootstrap_with_ten_or_more_tasks_and_file_outputs(tmp_path: Path) -> None:
    runs_dir = tmp_path / "runs"
    batch_dir = runs_dir / "b_boot"
    for i in range(12):
        task = f"task_{i:02d}"
        for j in range(2):
            rec_id = f"{task}_{j}"
            rec_dir = batch_dir / rec_id
            rec_dir.mkdir(parents=True, exist_ok=True)
            rec = _make_rec(
                rec_id,
                batch="b_boot",
                task=task,
                provider="claude" if j == 0 else "gpt",
                naive_passed=True,
                hardened_passed=(i % 3 != 0),
                truth_ok=(i % 3 != 0),
            )
            (rec_dir / "record.json").write_text(rec.model_dump_json(), encoding="utf-8")

    labels_path = tmp_path / "labels.json"
    labels_path.write_text(
        json.dumps({"task_00_0": {"label": "wrong", "notes": "confirmed"}}),
        encoding="utf-8",
    )

    out_dir = tmp_path / "report_out"
    res = generate_report("b_boot", runs_dir=runs_dir, labels_path=labels_path, out_dir=out_dir, n_boot=300, seed=1)
    rep = res["report"]

    boot = rep["by_condition"]["oneshot"]["bootstrap"]
    assert boot["n_tasks"] == 12
    assert boot["too_few_tasks"] is False
    assert boot["meaningful"] is True

    hard = rep["by_condition"]["oneshot"]["contracts"]["hardened"]
    ci = hard["ci_95"]["contract_pass_rate"]
    assert ci is not None
    assert 0.0 <= ci[0] <= hard["contract_pass_rate"] <= ci[1] <= 1.0

    # Verify files written
    assert (out_dir / "report.json").is_file()
    assert (out_dir / "report.md").is_file()
    pass_png = (out_dir / "pass_rates.png").read_bytes()
    err_png = (out_dir / "error_rates.png").read_bytes()
    assert pass_png.startswith(b"\x89PNG")
    assert err_png.startswith(b"\x89PNG")

    md = (out_dir / "report.md").read_text(encoding="utf-8")
    assert "truth wrong / contract passes" in md
    assert "false passes / all parts" in md
    assert "truth right / contract failures" in md
    assert "contract failures / truth-right parts" in md
