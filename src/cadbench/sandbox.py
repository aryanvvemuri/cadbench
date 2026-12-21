"""Run untrusted build123d code and export its bodies as STEP. Interface fixed."""

from __future__ import annotations

from pathlib import Path

from .schemas import ExecutionResult


def run_code(code: str, bodies: list[str], out_dir: Path, timeout_sec: float = 60.0) -> ExecutionResult:
    """Execute `code` in an isolated child process and export the shapes it assigns to `result`.

    `result` is one shape when bodies == ["part"], else a dict with exactly the names in `bodies`.
    Exports out_dir/<body>.step. Never raises for anything the code does.
    """
    raise NotImplementedError
