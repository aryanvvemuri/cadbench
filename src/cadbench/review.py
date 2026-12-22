"""Blind local 3D review UI and HTTP server for CAD submissions."""

from __future__ import annotations

import json
import mimetypes
import os
import random
import re
import shutil
import threading
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlparse

from .schemas import RunRecord

_TASKS_DIR = Path(__file__).resolve().parents[2] / "tasks"
_VALID_LABELS = {"right", "wrong", "unsure"}
_BODY_COLORS = [
    [0.24, 0.56, 0.85],
    [0.85, 0.52, 0.22],
    [0.22, 0.72, 0.55],
    [0.72, 0.42, 0.78],
    [0.80, 0.34, 0.36],
]


def _is_eligible(record: RunRecord) -> bool:
    return (
        not record.used_tools
        and not record.call_error
        and record.execution is not None
        and record.execution.ok
    )


def _has_verdict_disagreement(record: RunRecord) -> bool:
    if record.truth is None:
        return False
    hardened_diff = record.hardened is not None and record.truth.ok != record.hardened.passed
    naive_diff = record.naive is not None and record.truth.ok != record.naive.passed
    return hardened_diff or naive_diff


def _dedup_records(records: list[tuple[RunRecord, Path]]) -> list[tuple[RunRecord, Path]]:
    """De-duplicate records with identical non-empty code on the same task."""
    ordered = sorted(
        records,
        key=lambda item: (not _has_verdict_disagreement(item[0]), item[0].id),
    )
    seen: set[tuple[str, str]] = set()
    kept: list[tuple[RunRecord, Path]] = []
    for record, rec_dir in ordered:
        normalized = record.code.strip()
        if normalized:
            key = (record.task, normalized)
            if key in seen:
                continue
            seen.add(key)
        kept.append((record, rec_dir))
    return kept


def _resolve_step_path(raw_path: str, rec_dir: Path, body_name: str) -> Path:
    candidate = Path(raw_path)
    if candidate.is_absolute() and candidate.exists():
        return candidate
    rel_to_record = rec_dir / raw_path
    if rel_to_record.exists():
        return rel_to_record
    if candidate.exists():
        return candidate
    for suffix in (".step", ".brep"):
        fallback = rec_dir / f"{body_name}{suffix}"
        if fallback.exists():
            return fallback
    raise FileNotFoundError(f"STEP or BREP file not found for body {body_name!r}: {raw_path}")


def _read_task_texts(tasks_root: Path, task: str) -> tuple[str, str]:
    task_dir = tasks_root / task
    prompt_path = task_dir / "prompt.md"
    rubric_path = task_dir / "rubric.md"
    if not rubric_path.exists():
        rubric_path = tasks_root / "rubric.md"
    prompt = prompt_path.read_text(encoding="utf-8") if prompt_path.exists() else ""
    rubric = rubric_path.read_text(encoding="utf-8") if rubric_path.exists() else ""
    return prompt, rubric


def _export_body_mesh(step_path: Path, stl_path: Path) -> dict[str, Any]:
    from build123d import export_stl, import_brep, import_step

    reader = import_brep if step_path.suffix.lower() == ".brep" else import_step
    shape = reader(step_path)
    bb = shape.bounding_box()
    volume = float(shape.compute_volume())
    diag = float(bb.diagonal)
    tol = min(0.05, max(0.005, diag / 500.0)) if diag > 0 else 0.01

    stl_path.parent.mkdir(parents=True, exist_ok=True)
    export_stl(shape, stl_path, tolerance=tol, angular_tolerance=0.2)

    # Strip OCCT/path metadata from the 80-byte binary STL header.
    data = bytearray(stl_path.read_bytes())
    if len(data) >= 80:
        data[:80] = b"CADBENCH_MESH".ljust(80, b"\x00")
        stl_path.write_bytes(bytes(data))

    return {
        "volume": round(volume, 4),
        "bbox": {
            "min": [round(float(bb.min.X), 4), round(float(bb.min.Y), 4), round(float(bb.min.Z), 4)],
            "max": [round(float(bb.max.X), 4), round(float(bb.max.Y), 4), round(float(bb.max.Z), 4)],
            "size": [round(float(bb.size.X), 4), round(float(bb.size.Y), 4), round(float(bb.size.Z), 4)],
        },
    }


def _safe_slug(name: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_-]+", "_", name).strip("_")
    return cleaned or "body"


def build_review(
    batch: str,
    runs_dir: Path | str = Path("runs"),
    out_dir: Path | str = Path("review"),
    sample: int = 100,
    seed: int = 0,
    tasks_dir: Path | str | None = None,
) -> dict[str, Any]:
    """Build a blinded local review site under `out_dir/site` and mapping in `out_dir/mapping.json`."""
    runs_root = Path(runs_dir)
    batch_dir = runs_root / batch
    if not batch_dir.exists():
        raise FileNotFoundError(f"Batch directory not found: {batch_dir}")

    tasks_root = Path(tasks_dir) if tasks_dir is not None else _TASKS_DIR
    out_path = Path(out_dir)
    site_dir = out_path / "site"
    meshes_dir = site_dir / "meshes"

    if site_dir.exists():
        shutil.rmtree(site_dir)
    meshes_dir.mkdir(parents=True, exist_ok=True)

    loaded: list[tuple[RunRecord, Path]] = []
    for record_file in sorted(batch_dir.glob("*/record.json")):
        rec = RunRecord.model_validate_json(record_file.read_text(encoding="utf-8"))
        if _is_eligible(rec):
            loaded.append((rec, record_file.parent))

    deduped = _dedup_records(loaded)
    disagreements = [item for item in deduped if _has_verdict_disagreement(item[0])]
    rest = [item for item in deduped if not _has_verdict_disagreement(item[0])]

    rng = random.Random(seed)
    if sample <= 0:
        sampled_rest: list[tuple[RunRecord, Path]] = []
    elif len(rest) <= sample:
        sampled_rest = list(rest)
    else:
        sampled_rest = rng.sample(rest, sample)

    selected = disagreements + sampled_rest
    rng.shuffle(selected)

    items: list[dict[str, Any]] = []
    mapping: dict[str, dict[str, Any]] = {}
    used_tokens: set[str] = set()

    for record, rec_dir in selected:
        token = f"{rng.getrandbits(96):024x}"
        while token in used_tokens:
            token = f"{rng.getrandbits(96):024x}"
        used_tokens.add(token)

        prompt, rubric = _read_task_texts(tasks_root, record.task)
        bodies_info: list[dict[str, Any]] = []
        assert record.execution is not None
        for idx, (body_name, raw_step) in enumerate(record.execution.bodies.items()):
            step_path = _resolve_step_path(raw_step, rec_dir, body_name)
            stl_filename = f"{token}_{idx}_{_safe_slug(body_name)}.stl"
            geom = _export_body_mesh(step_path, meshes_dir / stl_filename)
            bodies_info.append(
                {
                    "name": body_name,
                    "mesh": f"meshes/{stl_filename}",
                    "color": _BODY_COLORS[idx % len(_BODY_COLORS)],
                    "volume": geom["volume"],
                    "bbox": geom["bbox"],
                }
            )

        items.append(
            {
                "token": token,
                "task": record.task,
                "prompt": prompt,
                "rubric": rubric,
                "bodies": bodies_info,
            }
        )
        mapping[token] = {
            "record_id": record.id,
            "batch": record.batch,
            "task": record.task,
            "provider": record.provider,
            "model": record.model,
            "condition": record.condition,
            "attempt": record.attempt,
            "round": record.round,
        }

    (site_dir / "items.json").write_text(json.dumps(items, indent=2), encoding="utf-8")
    (site_dir / "style.css").write_text(_STYLE_CSS, encoding="utf-8")
    (site_dir / "viewer.js").write_text(_VIEWER_JS, encoding="utf-8")
    (site_dir / "index.html").write_text(_INDEX_HTML, encoding="utf-8")

    out_path.mkdir(parents=True, exist_ok=True)
    (out_path / "mapping.json").write_text(json.dumps(mapping, indent=2), encoding="utf-8")

    return {
        "batch": batch,
        "eligible": len(loaded),
        "deduped": len(deduped),
        "disagreements": len(disagreements),
        "sampled_rest": len(sampled_rest),
        "total_items": len(items),
        "site_dir": str(site_dir),
        "mapping_path": str(out_path / "mapping.json"),
    }


def _atomic_write_json(path: Path, payload: Any) -> None:
    tmp_path = path.with_suffix(".json.tmp")
    tmp_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    os.replace(tmp_path, path)


def make_server(out_dir: Path | str, port: int = 0) -> ThreadingHTTPServer:
    """Create a 127.0.0.1 HTTP server serving `out_dir/site` and persisting labels to `out_dir/labels.json`."""
    root = Path(out_dir).resolve()
    site_dir = (root / "site").resolve()
    mapping_path = root / "mapping.json"
    labels_path = root / "labels.json"

    if not site_dir.is_dir():
        raise FileNotFoundError(f"Review site directory not found: {site_dir}")
    if not mapping_path.is_file():
        raise FileNotFoundError(f"Review mapping file not found: {mapping_path}")

    mapping: dict[str, dict[str, Any]] = json.loads(mapping_path.read_text(encoding="utf-8"))
    record_to_token = {info["record_id"]: tok for tok, info in mapping.items()}
    lock = threading.Lock()

    def read_labels_locked() -> dict[str, dict[str, Any]]:
        if not labels_path.exists():
            return {}
        raw = json.loads(labels_path.read_text(encoding="utf-8"))
        return raw if isinstance(raw, dict) else {}

    def labels_by_token() -> dict[str, dict[str, Any]]:
        with lock:
            saved = read_labels_locked()
        result: dict[str, dict[str, Any]] = {}
        for rec_id, entry in saved.items():
            tok = record_to_token.get(rec_id)
            if tok is not None and isinstance(entry, dict):
                result[tok] = {
                    "label": entry.get("label"),
                    "notes": entry.get("notes", ""),
                }
        return result

    class ReviewHandler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:
            return

        def _send_bytes(self, status: int, content_type: str, body: bytes) -> None:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def _send_json(self, status: int, data: Any) -> None:
            self._send_bytes(
                status,
                "application/json; charset=utf-8",
                json.dumps(data).encode("utf-8"),
            )

        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            rel = unquote(parsed.path)

            if rel == "/api/items":
                items_file = site_dir / "items.json"
                self._send_bytes(
                    HTTPStatus.OK,
                    "application/json; charset=utf-8",
                    items_file.read_bytes(),
                )
                return

            if rel == "/api/labels":
                self._send_json(HTTPStatus.OK, labels_by_token())
                return

            if rel == "/":
                rel = "/index.html"

            target = (site_dir / rel.lstrip("/")).resolve()
            if not target.is_relative_to(site_dir) or not target.is_file():
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "not found"})
                return

            ctype, _ = mimetypes.guess_type(str(target))
            if target.suffix == ".stl":
                ctype = "application/octet-stream"
            elif ctype is None:
                ctype = "application/octet-stream"
            elif ctype.startswith("text/") or ctype in ("application/javascript", "application/json"):
                ctype = f"{ctype}; charset=utf-8"

            self._send_bytes(HTTPStatus.OK, ctype, target.read_bytes())

        def do_POST(self) -> None:
            parsed = urlparse(self.path)
            if parsed.path != "/api/label":
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "not found"})
                return

            try:
                length = int(self.headers.get("Content-Length", "0"))
                payload = json.loads(self.rfile.read(length).decode("utf-8"))
            except (ValueError, UnicodeDecodeError, json.JSONDecodeError):
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": "invalid json"})
                return

            if not isinstance(payload, dict):
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": "expected object"})
                return

            token = payload.get("token")
            if not isinstance(token, str) or token not in mapping:
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "unknown item"})
                return

            label = payload.get("label")
            if label == "":
                label = None
            if label is not None and label not in _VALID_LABELS:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": "invalid label"})
                return

            notes = payload.get("notes", "")
            if not isinstance(notes, str):
                notes = str(notes)

            info = mapping[token]
            rec_id = info["record_id"]

            with lock:
                saved = read_labels_locked()
                if label is None and not notes.strip():
                    saved.pop(rec_id, None)
                else:
                    saved[rec_id] = {
                        "record_id": rec_id,
                        "task": info["task"],
                        "label": label,
                        "notes": notes,
                    }
                _atomic_write_json(labels_path, saved)

            self._send_json(HTTPStatus.OK, {"saved": True, "token": token, "label": label, "notes": notes})

    return ThreadingHTTPServer(("127.0.0.1", port), ReviewHandler)


def serve(out_dir: Path | str, port: int = 8000) -> None:
    """Serve the blind review interface on 127.0.0.1:<port>."""
    server = make_server(out_dir, port=port)
    actual_port = server.server_address[1]
    print(f"Serving blind review UI at http://127.0.0.1:{actual_port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


_INDEX_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Geometry Review</title>
  <link rel="stylesheet" href="style.css">
</head>
<body>
  <header class="topbar">
    <div class="brand">Geometry Review</div>
    <div class="nav-group">
      <button id="prev-btn" type="button" title="Previous (Left Arrow)">&larr; Prev</button>
      <span id="progress-text">0 / 0</span>
      <button id="next-btn" type="button" title="Next (Right Arrow)">Next &rarr;</button>
      <button id="next-unlabeled-btn" type="button">Next Unlabeled</button>
    </div>
    <div class="meta-group">
      <span id="labeled-count">0 labeled</span>
      <button id="theme-btn" type="button">Theme</button>
    </div>
  </header>

  <main class="workspace">
    <section class="viewer-pane">
      <div class="canvas-wrap">
        <canvas id="gl-canvas"></canvas>
        <div class="canvas-hint">Drag: orbit &middot; Shift/Right-drag: pan &middot; Wheel: zoom</div>
        <div class="cam-buttons">
          <button id="zoom-in-btn" type="button" title="Zoom In">+</button>
          <button id="zoom-out-btn" type="button" title="Zoom Out">&minus;</button>
          <button id="reset-cam-btn" type="button">Reset View</button>
        </div>
      </div>

      <div class="controls-grid">
        <div class="panel">
          <div class="panel-header">
            <h2>Section Cuts (mm)</h2>
            <button id="reset-cuts-btn" type="button" class="small-btn">Reset Cuts</button>
          </div>
          <div class="cut-row">
            <label for="cut-x">X</label>
            <input id="cut-x" type="range" step="0.1">
            <span id="cut-x-val" class="mono"></span>
            <label class="flip-lbl"><input id="flip-x" type="checkbox"> Flip</label>
          </div>
          <div class="cut-row">
            <label for="cut-y">Y</label>
            <input id="cut-y" type="range" step="0.1">
            <span id="cut-y-val" class="mono"></span>
            <label class="flip-lbl"><input id="flip-y" type="checkbox"> Flip</label>
          </div>
          <div class="cut-row">
            <label for="cut-z">Z</label>
            <input id="cut-z" type="range" step="0.1">
            <span id="cut-z-val" class="mono"></span>
            <label class="flip-lbl"><input id="flip-z" type="checkbox"> Flip</label>
          </div>
        </div>

        <div class="panel">
          <h2>Bodies</h2>
          <div id="bodies-list" class="bodies-list"></div>
        </div>
      </div>
    </section>

    <aside class="info-pane">
      <div class="panel">
        <div class="panel-header">
          <h2 id="task-title">Task</h2>
          <span id="item-token" class="mono muted"></span>
        </div>
        <div class="label-bar">
          <button id="btn-right" class="rate-btn rate-right" type="button">Right (1)</button>
          <button id="btn-wrong" class="rate-btn rate-wrong" type="button">Wrong (2)</button>
          <button id="btn-unsure" class="rate-btn rate-unsure" type="button">Unsure (3)</button>
        </div>
        <div class="notes-wrap">
          <div class="panel-header">
            <label for="notes-box">Notes</label>
            <span id="save-status" class="muted">Ready</span>
          </div>
          <textarea id="notes-box" rows="3" placeholder="Optional inspection notes..."></textarea>
        </div>
      </div>

      <div class="panel scroll-panel">
        <h3>Prompt</h3>
        <pre id="prompt-text" class="doc-text"></pre>
        <h3>Rubric</h3>
        <pre id="rubric-text" class="doc-text"></pre>
      </div>
    </aside>
  </main>

  <script src="viewer.js"></script>
</body>
</html>
"""

_STYLE_CSS = """:root {
  --bg: #f6f7f9;
  --panel: #ffffff;
  --fg: #182026;
  --muted: #5c6873;
  --border: #d8dee4;
  --canvas-bg: #eef2f6;
  --btn-bg: #ffffff;
  --btn-hover: #edf2f7;
  --accent: #2563eb;
  --right: #15803d;
  --right-bg: #dcfce7;
  --wrong: #b91c1c;
  --wrong-bg: #fee2e2;
  --unsure: #a16207;
  --unsure-bg: #fef3c7;
}

@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    --bg: #11151a;
    --panel: #1a2028;
    --fg: #e6edf3;
    --muted: #9aa6b2;
    --border: #2d3643;
    --canvas-bg: #0c1015;
    --btn-bg: #222a35;
    --btn-hover: #2c3746;
    --accent: #60a5fa;
    --right: #4ade80;
    --right-bg: #14532d;
    --wrong: #f87171;
    --wrong-bg: #7f1d1d;
    --unsure: #fbbf24;
    --unsure-bg: #78350f;
  }
}

:root[data-theme="dark"] {
  --bg: #11151a;
  --panel: #1a2028;
  --fg: #e6edf3;
  --muted: #9aa6b2;
  --border: #2d3643;
  --canvas-bg: #0c1015;
  --btn-bg: #222a35;
  --btn-hover: #2c3746;
  --accent: #60a5fa;
  --right: #4ade80;
  --right-bg: #14532d;
  --wrong: #f87171;
  --wrong-bg: #7f1d1d;
  --unsure: #fbbf24;
  --unsure-bg: #78350f;
}

* { box-sizing: border-box; }
body {
  margin: 0;
  font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  background: var(--bg);
  color: var(--fg);
  line-height: 1.45;
}
.topbar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 10px 16px;
  background: var(--panel);
  border-bottom: 1px solid var(--border);
}
.brand { font-weight: 700; font-size: 16px; }
.nav-group, .meta-group { display: flex; align-items: center; gap: 10px; }
button {
  font: inherit;
  font-size: 13px;
  padding: 6px 11px;
  border-radius: 6px;
  border: 1px solid var(--border);
  background: var(--btn-bg);
  color: var(--fg);
  cursor: pointer;
}
button:hover { background: var(--btn-hover); }
button:disabled { opacity: 0.45; cursor: default; }
.small-btn { padding: 3px 8px; font-size: 12px; }
.workspace {
  display: grid;
  grid-template-columns: minmax(0, 1.35fr) minmax(320px, 1fr);
  gap: 14px;
  padding: 14px;
  max-width: 1600px;
  margin: 0 auto;
}
@media (max-width: 980px) {
  .workspace { grid-template-columns: 1fr; }
}
.viewer-pane { display: flex; flex-direction: column; gap: 12px; }
.canvas-wrap {
  position: relative;
  width: 100%;
  height: 520px;
  background: var(--canvas-bg);
  border: 1px solid var(--border);
  border-radius: 8px;
  overflow: hidden;
}
#gl-canvas { width: 100%; height: 100%; display: block; }
.canvas-hint {
  position: absolute;
  left: 10px;
  bottom: 8px;
  font-size: 12px;
  color: var(--muted);
  pointer-events: none;
}
.cam-buttons {
  position: absolute;
  right: 10px;
  top: 10px;
  display: flex;
  gap: 6px;
}
.controls-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}
@media (max-width: 720px) {
  .controls-grid { grid-template-columns: 1fr; }
}
.panel {
  background: var(--panel);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 12px;
}
.panel h2, .panel h3 { margin: 0 0 8px 0; font-size: 14px; }
.panel-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 8px;
}
.cut-row {
  display: grid;
  grid-template-columns: 18px 1fr 70px auto;
  align-items: center;
  gap: 8px;
  margin-bottom: 6px;
  font-size: 13px;
}
.flip-lbl { display: flex; align-items: center; gap: 4px; font-size: 12px; color: var(--muted); }
.bodies-list { display: flex; flex-direction: column; gap: 8px; max-height: 180px; overflow-y: auto; }
.body-card {
  border: 1px solid var(--border);
  border-radius: 6px;
  padding: 7px 9px;
  font-size: 12px;
}
.body-head { display: flex; align-items: center; gap: 8px; font-weight: 600; margin-bottom: 3px; }
.swatch { width: 11px; height: 11px; border-radius: 3px; display: inline-block; }
.info-pane { display: flex; flex-direction: column; gap: 12px; }
.label-bar { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin-bottom: 10px; }
.rate-btn { font-weight: 600; padding: 9px 10px; }
.rate-right.active { background: var(--right-bg); color: var(--right); border-color: var(--right); }
.rate-wrong.active { background: var(--wrong-bg); color: var(--wrong); border-color: var(--wrong); }
.rate-unsure.active { background: var(--unsure-bg); color: var(--unsure); border-color: var(--unsure); }
.notes-wrap textarea {
  width: 100%;
  resize: vertical;
  font: inherit;
  font-size: 13px;
  padding: 8px;
  border-radius: 6px;
  border: 1px solid var(--border);
  background: var(--bg);
  color: var(--fg);
}
.scroll-panel { max-height: 540px; overflow-y: auto; }
.doc-text {
  white-space: pre-wrap;
  word-break: break-word;
  font-family: inherit;
  font-size: 13px;
  margin: 0 0 12px 0;
}
.mono { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12px; }
.muted { color: var(--muted); font-size: 12px; }
"""

_VIEWER_JS = """(function () {
  "use strict";

  const state = {
    items: [],
    labels: {},
    index: 0,
    meshes: [],
    visible: {},
    bbox: { min: [-10, -10, -10], max: [10, 10, 10] },
    cam: { yaw: 0.78, pitch: 0.55, dist: 120, target: [0, 0, 0] },
    cuts: { x: 10, y: 10, z: 10, flipX: false, flipY: false, flipZ: false },
    noteTimer: null
  };

  const canvas = document.getElementById("gl-canvas");
  const gl = canvas.getContext("webgl", { antialias: true }) || canvas.getContext("experimental-webgl");

  function compileShader(type, src) {
    const sh = gl.createShader(type);
    gl.shaderSource(sh, src);
    gl.compileShader(sh);
    return sh;
  }

  function createProgram(vsSrc, fsSrc) {
    const prog = gl.createProgram();
    gl.attachShader(prog, compileShader(gl.VERTEX_SHADER, vsSrc));
    gl.attachShader(prog, compileShader(gl.FRAGMENT_SHADER, fsSrc));
    gl.linkProgram(prog);
    return prog;
  }

  const meshProg = gl ? createProgram(
    `attribute vec3 aPos;
     attribute vec3 aNormal;
     uniform mat4 uMVP;
     varying vec3 vWorldPos;
     varying vec3 vNormal;
     void main() {
       vWorldPos = aPos;
       vNormal = aNormal;
       gl_Position = uMVP * vec4(aPos, 1.0);
     }`,
    `precision mediump float;
     varying vec3 vWorldPos;
     varying vec3 vNormal;
     uniform vec3 uColor;
     uniform vec3 uCutVal;
     uniform vec3 uCutSign;
     void main() {
       if ((vWorldPos.x - uCutVal.x) * uCutSign.x > 0.0001) discard;
       if ((vWorldPos.y - uCutVal.y) * uCutSign.y > 0.0001) discard;
       if ((vWorldPos.z - uCutVal.z) * uCutSign.z > 0.0001) discard;
       vec3 n = normalize(vNormal);
       vec3 base = uColor;
       if (!gl_FrontFacing) {
         n = -n;
         base = mix(uColor, vec3(0.88, 0.48, 0.14), 0.55);
       }
       float d1 = max(dot(n, normalize(vec3(0.55, 0.42, 0.72))), 0.0);
       float d2 = max(dot(n, normalize(vec3(-0.65, -0.50, 0.35))), 0.0);
       float lit = min(0.28 + 0.55 * d1 + 0.25 * d2, 1.0);
       gl_FragColor = vec4(base * lit, 1.0);
     }`
  ) : null;

  const lineProg = gl ? createProgram(
    `attribute vec3 aPos;
     attribute vec3 aColor;
     uniform mat4 uMVP;
     varying vec3 vColor;
     void main() {
       vColor = aColor;
       gl_Position = uMVP * vec4(aPos, 1.0);
     }`,
    `precision mediump float;
     varying vec3 vColor;
     void main() { gl_FragColor = vec4(vColor, 1.0); }`
  ) : null;

  function mat4Multiply(a, b) {
    const out = new Float32Array(16);
    for (let c = 0; c < 4; c++) {
      for (let r = 0; r < 4; r++) {
        out[c * 4 + r] =
          a[r] * b[c * 4] +
          a[4 + r] * b[c * 4 + 1] +
          a[8 + r] * b[c * 4 + 2] +
          a[12 + r] * b[c * 4 + 3];
      }
    }
    return out;
  }

  function mat4Perspective(fovRad, aspect, near, far) {
    const f = 1.0 / Math.tan(fovRad / 2);
    const nf = 1 / (near - far);
    return new Float32Array([
      f / aspect, 0, 0, 0,
      0, f, 0, 0,
      0, 0, (far + near) * nf, -1,
      0, 0, 2 * far * near * nf, 0
    ]);
  }

  function norm3(v) {
    const l = Math.hypot(v[0], v[1], v[2]) || 1;
    return [v[0] / l, v[1] / l, v[2] / l];
  }

  function cross3(a, b) {
    return [
      a[1] * b[2] - a[2] * b[1],
      a[2] * b[0] - a[0] * b[2],
      a[0] * b[1] - a[1] * b[0]
    ];
  }

  function dot3(a, b) {
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  }

  function mat4LookAt(eye, target, up) {
    const f = norm3([target[0] - eye[0], target[1] - eye[1], target[2] - eye[2]]);
    const s = norm3(cross3(f, up));
    const u = cross3(s, f);
    return new Float32Array([
      s[0], u[0], -f[0], 0,
      s[1], u[1], -f[1], 0,
      s[2], u[2], -f[2], 0,
      -dot3(s, eye), -dot3(u, eye), dot3(f, eye), 1
    ]);
  }

  function parseBinaryStl(buf) {
    const dv = new DataView(buf);
    const count = dv.getUint32(80, true);
    const pos = new Float32Array(count * 9);
    const norm = new Float32Array(count * 9);
    for (let i = 0; i < count; i++) {
      const off = 84 + i * 50;
      let nx = dv.getFloat32(off, true);
      let ny = dv.getFloat32(off + 4, true);
      let nz = dv.getFloat32(off + 8, true);
      const p0 = [dv.getFloat32(off + 12, true), dv.getFloat32(off + 16, true), dv.getFloat32(off + 20, true)];
      const p1 = [dv.getFloat32(off + 24, true), dv.getFloat32(off + 28, true), dv.getFloat32(off + 32, true)];
      const p2 = [dv.getFloat32(off + 36, true), dv.getFloat32(off + 40, true), dv.getFloat32(off + 44, true)];
      if (Math.hypot(nx, ny, nz) < 1e-6) {
        const c = norm3(cross3([p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]], [p2[0] - p0[0], p2[1] - p0[1], p2[2] - p0[2]]));
        nx = c[0]; ny = c[1]; nz = c[2];
      }
      const base = i * 9;
      pos.set(p0, base); pos.set(p1, base + 3); pos.set(p2, base + 6);
      for (let k = 0; k < 3; k++) {
        norm[base + k * 3] = nx;
        norm[base + k * 3 + 1] = ny;
        norm[base + k * 3 + 2] = nz;
      }
    }
    return { pos, norm, vertCount: count * 3 };
  }

  let guideBuf = null;
  let guideCount = 0;

  function buildGuides(bbox) {
    if (!gl) return;
    const [x0, y0, z0] = bbox.min;
    const [x1, y1, z1] = bbox.max;
    const span = Math.max(x1 - x0, y1 - y0, z1 - z0, 10) * 0.28;
    const g = [0.55, 0.58, 0.62];
    const verts = [];
    function seg(a, b, c) {
      verts.push(a[0], a[1], a[2], c[0], c[1], c[2], b[0], b[1], b[2], c[0], c[1], c[2]);
    }
    const corners = [
      [x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0],
      [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]
    ];
    const edges = [[0,1],[1,2],[2,3],[3,0],[4,5],[5,6],[6,7],[7,4],[0,4],[1,5],[2,6],[3,7]];
    for (const [i, j] of edges) seg(corners[i], corners[j], g);
    seg([x0, y0, z0], [x0 + span, y0, z0], [0.9, 0.25, 0.25]);
    seg([x0, y0, z0], [x0, y0 + span, z0], [0.25, 0.8, 0.35]);
    seg([x0, y0, z0], [x0, y0, z0 + span], [0.25, 0.55, 0.95]);
    if (guideBuf) gl.deleteBuffer(guideBuf);
    guideBuf = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, guideBuf);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(verts), gl.STATIC_DRAW);
    guideCount = verts.length / 6;
  }

  function resizeCanvas() {
    const dpr = window.devicePixelRatio || 1;
    const w = Math.max(1, Math.floor(canvas.clientWidth * dpr));
    const h = Math.max(1, Math.floor(canvas.clientHeight * dpr));
    if (canvas.width !== w || canvas.height !== h) {
      canvas.width = w;
      canvas.height = h;
    }
  }

  function render() {
    if (!gl) return;
    resizeCanvas();
    gl.viewport(0, 0, canvas.width, canvas.height);
    const dark = document.documentElement.getAttribute("data-theme") === "dark" ||
      (!document.documentElement.getAttribute("data-theme") && window.matchMedia("(prefers-color-scheme: dark)").matches);
    if (dark) gl.clearColor(0.05, 0.065, 0.085, 1);
    else gl.clearColor(0.93, 0.95, 0.97, 1);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.enable(gl.DEPTH_TEST);
    gl.disable(gl.CULL_FACE);

    const { yaw, pitch, dist, target } = state.cam;
    const eye = [
      target[0] + dist * Math.cos(pitch) * Math.cos(yaw),
      target[1] + dist * Math.cos(pitch) * Math.sin(yaw),
      target[2] + dist * Math.sin(pitch)
    ];
    const proj = mat4Perspective(Math.PI / 4, canvas.width / canvas.height, Math.max(0.05, dist * 0.005), dist * 20 + 100);
    const view = mat4LookAt(eye, target, [0, 0, 1]);
    const mvp = mat4Multiply(proj, view);

    if (guideBuf && guideCount > 0) {
      gl.useProgram(lineProg);
      gl.uniformMatrix4fv(gl.getUniformLocation(lineProg, "uMVP"), false, mvp);
      gl.bindBuffer(gl.ARRAY_BUFFER, guideBuf);
      const aPos = gl.getAttribLocation(lineProg, "aPos");
      const aCol = gl.getAttribLocation(lineProg, "aColor");
      gl.enableVertexAttribArray(aPos);
      gl.enableVertexAttribArray(aCol);
      gl.vertexAttribPointer(aPos, 3, gl.FLOAT, false, 24, 0);
      gl.vertexAttribPointer(aCol, 3, gl.FLOAT, false, 24, 12);
      gl.drawArrays(gl.LINES, 0, guideCount);
    }

    gl.useProgram(meshProg);
    gl.uniformMatrix4fv(gl.getUniformLocation(meshProg, "uMVP"), false, mvp);
    gl.uniform3f(gl.getUniformLocation(meshProg, "uCutVal"), state.cuts.x, state.cuts.y, state.cuts.z);
    gl.uniform3f(
      gl.getUniformLocation(meshProg, "uCutSign"),
      state.cuts.flipX ? -1.0 : 1.0,
      state.cuts.flipY ? -1.0 : 1.0,
      state.cuts.flipZ ? -1.0 : 1.0
    );
    const aPos = gl.getAttribLocation(meshProg, "aPos");
    const aNorm = gl.getAttribLocation(meshProg, "aNormal");
    const uCol = gl.getUniformLocation(meshProg, "uColor");

    for (const m of state.meshes) {
      if (!state.visible[m.name]) continue;
      gl.uniform3fv(uCol, m.color);
      gl.bindBuffer(gl.ARRAY_BUFFER, m.posBuf);
      gl.enableVertexAttribArray(aPos);
      gl.vertexAttribPointer(aPos, 3, gl.FLOAT, false, 0, 0);
      gl.bindBuffer(gl.ARRAY_BUFFER, m.normBuf);
      gl.enableVertexAttribArray(aNorm);
      gl.vertexAttribPointer(aNorm, 3, gl.FLOAT, false, 0, 0);
      gl.drawArrays(gl.TRIANGLES, 0, m.vertCount);
    }
  }

  function resetCamera() {
    const mn = state.bbox.min;
    const mx = state.bbox.max;
    const cx = (mn[0] + mx[0]) / 2;
    const cy = (mn[1] + mx[1]) / 2;
    const cz = (mn[2] + mx[2]) / 2;
    const diag = Math.hypot(mx[0] - mn[0], mx[1] - mn[1], mx[2] - mn[2]) || 20;
    state.cam = { yaw: 0.78, pitch: 0.55, dist: diag * 1.65, target: [cx, cy, cz] };
    render();
  }

  function setupSliders() {
    const axes = [["x", 0, "flipX"], ["y", 1, "flipY"], ["z", 2, "flipZ"]];
    for (const [ax, idx, flipKey] of axes) {
      const lo = state.bbox.min[idx] - 0.5;
      const hi = state.bbox.max[idx] + 0.5;
      const slider = document.getElementById("cut-" + ax);
      const flip = document.getElementById("flip-" + ax);
      const valEl = document.getElementById("cut-" + ax + "-val");
      slider.min = lo.toFixed(2);
      slider.max = hi.toFixed(2);
      flip.checked = false;
      state.cuts[flipKey] = false;
      state.cuts[ax] = hi;
      slider.value = hi.toFixed(2);
      valEl.textContent = hi.toFixed(1);
    }
  }

  function updateCutFromUi() {
    const axes = [["x", "flipX"], ["y", "flipY"], ["z", "flipZ"]];
    for (const [ax, flipKey] of axes) {
      const slider = document.getElementById("cut-" + ax);
      const flip = document.getElementById("flip-" + ax);
      const valEl = document.getElementById("cut-" + ax + "-val");
      const prevFlip = state.cuts[flipKey];
      state.cuts[flipKey] = flip.checked;
      if (flip.checked !== prevFlip) {
        slider.value = flip.checked ? slider.min : slider.max;
      }
      state.cuts[ax] = parseFloat(slider.value);
      valEl.textContent = (flip.checked ? ">= " : "<= ") + state.cuts[ax].toFixed(1);
    }
    render();
  }

  async function saveCurrentLabel(labelValue) {
    const item = state.items[state.index];
    if (!item) return;
    const notes = document.getElementById("notes-box").value;
    const statusEl = document.getElementById("save-status");
    statusEl.textContent = "Saving...";
    state.labels[item.token] = { label: labelValue, notes };
    updateLabelUi();
    const res = await fetch("/api/label", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ token: item.token, label: labelValue, notes })
    });
    statusEl.textContent = res.status >= 200 && res.status < 300 ? "Saved" : "Save error";
  }

  function updateLabelUi() {
    const item = state.items[state.index];
    const current = item ? (state.labels[item.token] || {}) : {};
    const lbl = current.label || null;
    document.getElementById("btn-right").classList.toggle("active", lbl === "right");
    document.getElementById("btn-wrong").classList.toggle("active", lbl === "wrong");
    document.getElementById("btn-unsure").classList.toggle("active", lbl === "unsure");

    let count = 0;
    for (const it of state.items) {
      const entry = state.labels[it.token];
      if (entry && entry.label) count += 1;
    }
    document.getElementById("labeled-count").textContent = count + " / " + state.items.length + " labeled";
  }

  async function loadItem(idx) {
    if (!state.items.length) return;
    state.index = Math.max(0, Math.min(idx, state.items.length - 1));
    const item = state.items[state.index];

    document.getElementById("progress-text").textContent = (state.index + 1) + " / " + state.items.length;
    document.getElementById("prev-btn").disabled = state.index === 0;
    document.getElementById("next-btn").disabled = state.index === state.items.length - 1;
    document.getElementById("task-title").textContent = item.task;
    document.getElementById("item-token").textContent = item.token.slice(0, 10);
    document.getElementById("prompt-text").textContent = item.prompt || "(No prompt)";
    document.getElementById("rubric-text").textContent = item.rubric || "(No rubric)";

    const saved = state.labels[item.token] || {};
    document.getElementById("notes-box").value = saved.notes || "";
    document.getElementById("save-status").textContent = saved.label ? "Saved" : "Unlabeled";
    updateLabelUi();

    const listEl = document.getElementById("bodies-list");
    listEl.innerHTML = "";
    state.visible = {};

    const minAll = [Infinity, Infinity, Infinity];
    const maxAll = [-Infinity, -Infinity, -Infinity];
    for (const b of item.bodies) {
      state.visible[b.name] = true;
      for (let i = 0; i < 3; i++) {
        minAll[i] = Math.min(minAll[i], b.bbox.min[i]);
        maxAll[i] = Math.max(maxAll[i], b.bbox.max[i]);
      }
      const card = document.createElement("div");
      card.className = "body-card";
      const rgb = b.color.map(c => Math.round(c * 255)).join(",");
      card.innerHTML =
        `<label class="body-head">
           <input type="checkbox" checked data-body="${b.name}">
           <span class="swatch" style="background:rgb(${rgb})"></span>
           <span>${b.name}</span>
         </label>
         <div class="mono muted">Vol: ${b.volume.toFixed(2)} mm&sup3;</div>
         <div class="mono muted">Size: ${b.bbox.size.map(v => v.toFixed(2)).join(" x ")} mm</div>
         <div class="mono muted">Min: [${b.bbox.min.map(v => v.toFixed(2)).join(", ")}]</div>
         <div class="mono muted">Max: [${b.bbox.max.map(v => v.toFixed(2)).join(", ")}]</div>`;
      card.querySelector("input").addEventListener("change", (ev) => {
        state.visible[b.name] = ev.target.checked;
        render();
      });
      listEl.appendChild(card);
    }

    state.bbox = isFinite(minAll[0])
      ? { min: minAll, max: maxAll }
      : { min: [-10, -10, -10], max: [10, 10, 10] };

    buildGuides(state.bbox);
    setupSliders();
    updateCutFromUi();

    for (const old of state.meshes) {
      if (gl) {
        gl.deleteBuffer(old.posBuf);
        gl.deleteBuffer(old.normBuf);
      }
    }
    state.meshes = [];
    resetCamera();

    const loadedMeshes = await Promise.all(item.bodies.map(async (b) => {
      const resp = await fetch(b.mesh);
      const buf = await resp.arrayBuffer();
      const parsed = parseBinaryStl(buf);
      if (!gl) return null;
      const posBuf = gl.createBuffer();
      gl.bindBuffer(gl.ARRAY_BUFFER, posBuf);
      gl.bufferData(gl.ARRAY_BUFFER, parsed.pos, gl.STATIC_DRAW);
      const normBuf = gl.createBuffer();
      gl.bindBuffer(gl.ARRAY_BUFFER, normBuf);
      gl.bufferData(gl.ARRAY_BUFFER, parsed.norm, gl.STATIC_DRAW);
      return { name: b.name, color: b.color, posBuf, normBuf, vertCount: parsed.vertCount };
    }));
    state.meshes = loadedMeshes.filter(Boolean);
    render();
  }

  let dragMode = null;
  let lastX = 0;
  let lastY = 0;

  canvas.addEventListener("contextmenu", (e) => e.preventDefault());
  canvas.addEventListener("mousedown", (e) => {
    dragMode = (e.button === 2 || e.shiftKey) ? "pan" : "orbit";
    lastX = e.clientX;
    lastY = e.clientY;
  });
  window.addEventListener("mouseup", () => { dragMode = null; });
  window.addEventListener("mousemove", (e) => {
    if (!dragMode) return;
    const dx = e.clientX - lastX;
    const dy = e.clientY - lastY;
    lastX = e.clientX;
    lastY = e.clientY;
    if (dragMode === "orbit") {
      state.cam.yaw -= dx * 0.008;
      state.cam.pitch = Math.max(-1.54, Math.min(1.54, state.cam.pitch + dy * 0.008));
    } else {
      const scale = state.cam.dist * 0.0018;
      const { yaw, pitch } = state.cam;
      const fwd = [Math.cos(pitch) * Math.cos(yaw), Math.cos(pitch) * Math.sin(yaw), Math.sin(pitch)];
      const right = norm3(cross3([0, 0, 1], fwd));
      const up = cross3(fwd, right);
      for (let i = 0; i < 3; i++) {
        state.cam.target[i] += right[i] * dx * scale + up[i] * dy * scale;
      }
    }
    render();
  });
  canvas.addEventListener("wheel", (e) => {
    e.preventDefault();
    state.cam.dist = Math.max(1, state.cam.dist * Math.exp(e.deltaY * 0.0012));
    render();
  }, { passive: false });

  document.getElementById("zoom-in-btn").addEventListener("click", () => {
    state.cam.dist = Math.max(1, state.cam.dist * 0.8);
    render();
  });
  document.getElementById("zoom-out-btn").addEventListener("click", () => {
    state.cam.dist *= 1.25;
    render();
  });
  document.getElementById("reset-cam-btn").addEventListener("click", resetCamera);
  document.getElementById("reset-cuts-btn").addEventListener("click", () => {
    setupSliders();
    updateCutFromUi();
  });
  for (const id of ["cut-x", "cut-y", "cut-z", "flip-x", "flip-y", "flip-z"]) {
    document.getElementById(id).addEventListener("input", updateCutFromUi);
    document.getElementById(id).addEventListener("change", updateCutFromUi);
  }

  document.getElementById("prev-btn").addEventListener("click", () => loadItem(state.index - 1));
  document.getElementById("next-btn").addEventListener("click", () => loadItem(state.index + 1));
  document.getElementById("next-unlabeled-btn").addEventListener("click", () => {
    const n = state.items.length;
    for (let step = 1; step <= n; step++) {
      const idx = (state.index + step) % n;
      const entry = state.labels[state.items[idx].token];
      if (!entry || !entry.label) {
        loadItem(idx);
        return;
      }
    }
  });

  document.getElementById("btn-right").addEventListener("click", () => saveCurrentLabel("right"));
  document.getElementById("btn-wrong").addEventListener("click", () => saveCurrentLabel("wrong"));
  document.getElementById("btn-unsure").addEventListener("click", () => saveCurrentLabel("unsure"));

  document.getElementById("notes-box").addEventListener("input", () => {
    clearTimeout(state.noteTimer);
    document.getElementById("save-status").textContent = "Typing...";
    state.noteTimer = setTimeout(() => {
      const item = state.items[state.index];
      if (!item) return;
      const cur = state.labels[item.token] ? state.labels[item.token].label : null;
      saveCurrentLabel(cur);
    }, 250);
  });

  document.getElementById("theme-btn").addEventListener("click", () => {
    const cur = document.documentElement.getAttribute("data-theme");
    const next = cur === "dark" ? "light" : "dark";
    document.documentElement.setAttribute("data-theme", next);
    render();
  });

  window.addEventListener("keydown", (e) => {
    if (document.activeElement && document.activeElement.id === "notes-box") return;
    if (e.key === "1") saveCurrentLabel("right");
    else if (e.key === "2") saveCurrentLabel("wrong");
    else if (e.key === "3") saveCurrentLabel("unsure");
    else if (e.key === "ArrowLeft" || e.key === "p") loadItem(state.index - 1);
    else if (e.key === "ArrowRight" || e.key === "n") loadItem(state.index + 1);
  });

  window.addEventListener("resize", render);

  Promise.all([
    fetch("/api/items").then(r => r.json()),
    fetch("/api/labels").then(r => r.json())
  ]).then(([items, labels]) => {
    state.items = items;
    state.labels = labels || {};
    if (!items.length) {
      document.getElementById("task-title").textContent = "No eligible items";
      return;
    }
    const firstUnlabeled = items.findIndex(it => !(state.labels[it.token] && state.labels[it.token].label));
    loadItem(firstUnlabeled >= 0 ? firstUnlabeled : 0);
  });
})();
"""
