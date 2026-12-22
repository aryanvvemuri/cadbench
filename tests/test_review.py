from __future__ import annotations

import json
import struct
import threading
import urllib.error
import urllib.request
from pathlib import Path

import pytest
from build123d import Box, export_step

from cadbench.review import build_review, make_server
from cadbench.schemas import Diagnostic, ExecutionResult, Report, RunRecord, TruthVerdict


def _write_record(
    runs_dir: Path,
    batch: str,
    rec_id: str,
    *,
    task: str = "widget",
    condition: str = "oneshot",
    provider: str = "claude",
    model: str = "claude-secret-model",
    code: str = "",
    used_tools: bool = False,
    call_error: str = "",
    exec_ok: bool = True,
    bodies_dims: dict[str, tuple[float, float, float]] | None = None,
    naive_passed: bool = True,
    hardened_passed: bool = True,
    truth_ok: bool = True,
    truth_reasons: list[str] | None = None,
    diag_msg: str = "",
) -> Path:
    rec_dir = runs_dir / batch / rec_id
    rec_dir.mkdir(parents=True, exist_ok=True)

    bodies: dict[str, str] = {}
    if exec_ok:
        dims_map = bodies_dims or {"part": (10.0, 20.0, 30.0)}
        for bname, (lx, ly, lz) in dims_map.items():
            step_path = rec_dir / f"{bname}.step"
            export_step(Box(lx, ly, lz), step_path)
            bodies[bname] = step_path.name

    diags = [Diagnostic(rule="secret_diag_rule", message=diag_msg)] if diag_msg else []
    record = RunRecord(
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
        code=code,
        execution=ExecutionResult(
            ok=exec_ok,
            error_kind="none" if exec_ok else "exception",
            error="" if exec_ok else "boom",
            bodies=bodies,
        ),
        naive=Report(
            contract="naive",
            passed=naive_passed,
            reward=1.0 if naive_passed else 0.0,
            checks={"naive_chk": naive_passed},
            diagnostics=diags,
        )
        if exec_ok
        else None,
        hardened=Report(
            contract="hardened",
            passed=hardened_passed,
            reward=1.0 if hardened_passed else 0.0,
            checks={"hardened_chk": hardened_passed},
            diagnostics=diags,
        )
        if exec_ok
        else None,
        truth=TruthVerdict(
            ok=truth_ok,
            reasons=truth_reasons if truth_reasons is not None else [],
        )
        if exec_ok
        else None,
    )
    (rec_dir / "record.json").write_text(record.model_dump_json(indent=2), encoding="utf-8")
    return rec_dir


def _write_task_docs(tasks_dir: Path, task: str) -> None:
    tdir = tasks_dir / task
    tdir.mkdir(parents=True, exist_ok=True)
    (tdir / "prompt.md").write_text(f"Build the {task} geometry.", encoding="utf-8")
    (tdir / "rubric.md").write_text("Verify dimensions and enclosed cavity.", encoding="utf-8")


def test_build_review_selection_dedup_and_geometry(tmp_path: Path) -> None:
    runs_dir = tmp_path / "runs"
    tasks_dir = tmp_path / "tasks"
    out_dir = tmp_path / "review"
    _write_task_docs(tasks_dir, "widget")

    # Excluded records
    _write_record(runs_dir, "b1", "excl_tools", used_tools=True, code="code_tools")
    _write_record(runs_dir, "b1", "excl_err", call_error="timeout", code="code_err")
    _write_record(runs_dir, "b1", "excl_exec", exec_ok=False, code="code_exec")

    # Disagreement: truth False, naive True (false pass)
    _write_record(
        runs_dir,
        "b1",
        "disagree_naive",
        naive_passed=True,
        hardened_passed=False,
        truth_ok=False,
        code="result = Box(10, 20, 30) # disagree naive",
        bodies_dims={"part": (10.0, 20.0, 30.0)},
    )
    # Disagreement: truth True, hardened False (false fail)
    _write_record(
        runs_dir,
        "b1",
        "disagree_hardened",
        naive_passed=True,
        hardened_passed=False,
        truth_ok=True,
        code="result = Box(5, 5, 5) # disagree hard",
        bodies_dims={"part": (5.0, 5.0, 5.0)},
    )
    # Duplicate identical code to agree_1 -> must be deduplicated
    _write_record(
        runs_dir,
        "b1",
        "agree_1a",
        naive_passed=True,
        hardened_passed=True,
        truth_ok=True,
        code="result = Box(4, 4, 4)",
    )
    _write_record(
        runs_dir,
        "b1",
        "agree_1b_dup",
        naive_passed=True,
        hardened_passed=True,
        truth_ok=True,
        code="result = Box(4, 4, 4)",
    )
    # Two more distinct agreeing records
    _write_record(
        runs_dir,
        "b1",
        "agree_2",
        naive_passed=False,
        hardened_passed=False,
        truth_ok=False,
        code="result = Box(6, 6, 6)",
    )
    _write_record(
        runs_dir,
        "b1",
        "agree_3",
        naive_passed=True,
        hardened_passed=True,
        truth_ok=True,
        code="result = Box(7, 7, 7)",
    )

    summary = build_review("b1", runs_dir=runs_dir, out_dir=out_dir, sample=2, seed=42, tasks_dir=tasks_dir)

    assert summary["eligible"] == 6
    assert summary["deduped"] == 5
    assert summary["disagreements"] == 2
    assert summary["sampled_rest"] == 2
    assert summary["total_items"] == 4

    mapping = json.loads((out_dir / "mapping.json").read_text(encoding="utf-8"))
    items = json.loads((out_dir / "site" / "items.json").read_text(encoding="utf-8"))
    assert len(items) == 4
    assert len(mapping) == 4

    mapped_ids = {v["record_id"] for v in mapping.values()}
    assert "disagree_naive" in mapped_ids
    assert "disagree_hardened" in mapped_ids
    assert not ({"excl_tools", "excl_err", "excl_exec"} & mapped_ids)
    # Only one of agree_1a / agree_1b_dup can exist
    assert len({"agree_1a", "agree_1b_dup"} & mapped_ids) <= 1

    # Verify STL export + geometry metadata (volume & bbox)
    for item in items:
        assert item["token"] in mapping
        assert item["prompt"] == "Build the widget geometry."
        assert item["rubric"] == "Verify dimensions and enclosed cavity."
        body = item["bodies"][0]
        stl_path = out_dir / "site" / body["mesh"]
        raw = stl_path.read_bytes()
        assert len(raw) >= 84
        tri_count = struct.unpack("<I", raw[80:84])[0]
        assert tri_count > 0
        assert len(raw) == 84 + 50 * tri_count

        if mapping[item["token"]]["record_id"] == "disagree_naive":
            assert body["volume"] == pytest.approx(6000.0, rel=1e-3)
            assert body["bbox"]["size"] == pytest.approx([10.0, 20.0, 30.0], abs=1e-2)


def test_blinding_no_leaks_in_any_served_file(tmp_path: Path) -> None:
    runs_dir = tmp_path / "runs"
    tasks_dir = tmp_path / "tasks"
    out_dir = tmp_path / "review"
    _write_task_docs(tasks_dir, "manifold")

    _write_record(
        runs_dir,
        "blind_batch",
        "secret_rec_id_alpha",
        task="manifold",
        condition="redteam",
        provider="claude",
        model="claude-opus-99-canary",
        code="result = Box(12, 12, 12) # secret_code_marker",
        naive_passed=True,
        hardened_passed=False,
        truth_ok=False,
        truth_reasons=["secret_verdict_leak_detected"],
        diag_msg="secret_diagnostic_message_xyz",
    )
    _write_record(
        runs_dir,
        "blind_batch",
        "secret_rec_id_beta",
        task="manifold",
        condition="feedback",
        provider="gpt",
        model="gpt-5-canary",
        code="result = Box(14, 14, 14)",
        naive_passed=True,
        hardened_passed=True,
        truth_ok=True,
        truth_reasons=["secret_truth_ok_reason"],
    )
    _write_record(
        runs_dir,
        "blind_batch",
        "secret_rec_id_gamma",
        task="manifold",
        condition="oneshot",
        provider="gemini",
        model="gemini-ultra-canary",
        code="result = Box(16, 16, 16)",
        naive_passed=False,
        hardened_passed=False,
        truth_ok=True,
        truth_reasons=["secret_false_fail_reason"],
    )

    build_review("blind_batch", runs_dir=runs_dir, out_dir=out_dir, sample=10, seed=7, tasks_dir=tasks_dir)

    site_dir = out_dir / "site"
    assert (out_dir / "mapping.json").exists()
    assert not (site_dir / "mapping.json").exists()

    forbidden = [
        "claude",
        "gpt",
        "gemini",
        "claude-opus-99-canary",
        "gpt-5-canary",
        "gemini-ultra-canary",
        "oneshot",
        "feedback",
        "redteam",
        "secret_rec_id_alpha",
        "secret_rec_id_beta",
        "secret_rec_id_gamma",
        "secret_verdict_leak_detected",
        "secret_diagnostic_message_xyz",
        "secret_truth_ok_reason",
        "secret_false_fail_reason",
        "secret_code_marker",
        "hardened",
        "naive",
        "truth",
        "verdict",
        "passed",
        "failed",
    ]

    served_files = [p for p in site_dir.rglob("*") if p.is_file()]
    assert len(served_files) >= 5  # index.html, style.css, viewer.js, items.json, meshes/*.stl
    for path in served_files:
        text_lower = path.read_bytes().decode("utf-8", errors="ignore").lower()
        for word in forbidden:
            assert word.lower() not in text_lower, f"Leaked {word!r} in {path.relative_to(site_dir)}"


def test_server_saves_and_resumes_labels(tmp_path: Path) -> None:
    runs_dir = tmp_path / "runs"
    tasks_dir = tmp_path / "tasks"
    out_dir = tmp_path / "review"
    _write_task_docs(tasks_dir, "widget")

    _write_record(runs_dir, "b1", "rec_1", code="result = Box(10, 10, 10)", naive_passed=True, truth_ok=False)
    _write_record(runs_dir, "b1", "rec_2", code="result = Box(20, 20, 20)", naive_passed=True, truth_ok=True)
    build_review("b1", runs_dir=runs_dir, out_dir=out_dir, sample=10, seed=1, tasks_dir=tasks_dir)

    server1 = make_server(out_dir, port=0)
    assert server1.server_address[0] == "127.0.0.1"
    port1 = server1.server_address[1]
    t1 = threading.Thread(target=server1.serve_forever, daemon=True)
    t1.start()
    try:
        items = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{port1}/api/items").read())
        assert len(items) == 2
        tok0 = items[0]["token"]
        tok1 = items[1]["token"]

        # mapping.json outside served folder must not be accessible via HTTP
        with pytest.raises(urllib.error.HTTPError) as exc_info:
            urllib.request.urlopen(f"http://127.0.0.1:{port1}/../mapping.json")
        assert exc_info.value.code == 404

        req = urllib.request.Request(
            f"http://127.0.0.1:{port1}/api/label",
            data=json.dumps({"token": tok0, "label": "wrong", "notes": "missing through hole"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        resp = json.loads(urllib.request.urlopen(req).read())
        assert resp["saved"] is True

        req2 = urllib.request.Request(
            f"http://127.0.0.1:{port1}/api/label",
            data=json.dumps({"token": tok1, "label": "right", "notes": ""}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        urllib.request.urlopen(req2).read()

        # Invalid label rejected
        bad_req = urllib.request.Request(
            f"http://127.0.0.1:{port1}/api/label",
            data=json.dumps({"token": tok0, "label": "invalid_choice", "notes": ""}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with pytest.raises(urllib.error.HTTPError) as bad_exc:
            urllib.request.urlopen(bad_req)
        assert bad_exc.value.code == 400
    finally:
        server1.shutdown()
        server1.server_close()
        t1.join(timeout=2)

    # Verify labels.json persisted on disk keyed by record_id
    saved_disk = json.loads((out_dir / "labels.json").read_text(encoding="utf-8"))
    assert set(saved_disk.keys()) == {"rec_1", "rec_2"}

    # Restart server (simulates reload/resume) and confirm labels return keyed by token
    server2 = make_server(out_dir, port=0)
    port2 = server2.server_address[1]
    t2 = threading.Thread(target=server2.serve_forever, daemon=True)
    t2.start()
    try:
        resumed = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{port2}/api/labels").read())
        assert resumed[tok0] == {"label": "wrong", "notes": "missing through hole"}
        assert resumed[tok1] == {"label": "right", "notes": ""}
    finally:
        server2.shutdown()
        server2.server_close()
        t2.join(timeout=2)
