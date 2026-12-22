"""Run untrusted build123d code and export its bodies as STEP (or BREP). Interface fixed.

The code runs under macOS sandbox-exec with a deny-by-default profile. Nothing the child
says is trusted: success means exit code 0 plus the expected regular files.
"""

from __future__ import annotations

import json
import math
import os
import selectors
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import time
from functools import lru_cache
from pathlib import Path

from .schemas import ExecutionResult

SANDBOX_EXEC = "/usr/bin/sandbox-exec"
CHILD = Path(__file__).resolve().with_name("_sandbox_child.py")
MAX_STEP_BYTES = 50 * 1024 * 1024
MAX_STREAM_BYTES = 20 * 1024
SUFFIXES = (".step", ".brep")


class SandboxUnavailable(RuntimeError):
    """sandbox-exec cannot be used. Code is never run without it."""


@lru_cache(maxsize=None)
def _require_sandbox(sandbox_exec: str) -> None:
    try:
        probe = subprocess.run(
            [sandbox_exec, "-p", "(version 1)(allow default)", "/usr/bin/true"],
            capture_output=True, timeout=30,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise SandboxUnavailable(f"cannot run {sandbox_exec}; refusing to run code unsandboxed: {exc}") from exc
    if probe.returncode != 0:
        detail = probe.stderr.decode(errors="replace").strip()
        raise SandboxUnavailable(
            f"{sandbox_exec} does not work here (already inside a sandbox?); "
            f"refusing to run code unsandboxed: {detail}"
        )


def _sbpl(path: str | Path) -> str:
    return json.dumps(str(path), ensure_ascii=False)


def _profile(work: Path) -> str:
    """Deny everything, then allow only what Python and OpenCASCADE need."""
    python = os.path.realpath(sys.executable)
    # Both the names Python uses (may go through symlinks) and where they really are.
    trees = {p for d in (sys.prefix, sys.base_prefix) for p in (os.path.abspath(d), os.path.realpath(d))}
    files = {str(CHILD)}
    links = set()  # symlinks met on the way from the venv interpreter to the real one
    hop = os.path.abspath(sys.executable)
    while os.path.islink(hop):
        links.add(hop)
        hop = os.path.normpath(os.path.join(os.path.dirname(hop), os.readlink(hop)))
    links.add(hop)

    ancestors = {"/"}
    for p in [*trees, *files, *links, str(work)]:
        ancestors.update(str(a) for a in Path(p).parents)
    for p in list(links):
        for a in [p, *map(str, Path(p).parents)]:
            if os.path.islink(a):
                links.add(a)

    system = ["/System", "/usr/lib", "/usr/share", "/Library/Fonts", "/private/var/db/dyld",
              "/private/var/db/timezone"]
    read = [f"(subpath {_sbpl(p)})" for p in [*system, *sorted(trees), str(work)]]
    read += [f"(literal {_sbpl(p)})" for p in sorted(files | links)]
    read += ['(literal "/")', '(literal "/dev/null")', '(literal "/dev/zero")',
             '(literal "/dev/random")', '(literal "/dev/urandom")']
    metadata = [f"(literal {_sbpl(p)})" for p in sorted(ancestors | {"/tmp", "/var", "/etc"})]

    return "\n".join([
        "(version 1)",
        "(deny default)",
        f"(allow process-exec (literal {_sbpl(python)}))",
        # By name, so kern.proc* (other processes' arguments) stays unreadable.
        '(allow sysctl-read (sysctl-name-prefix "hw.") (sysctl-name-prefix "machdep.cpu.")'
        ' (sysctl-name "kern.ostype" "kern.osrelease" "kern.osversion" "kern.osproductversion"'
        ' "kern.version" "kern.hostname" "kern.argmax" "kern.maxfilesperproc" "kern.usrstack64"))',
        "(deny process-info*)",
        "(allow process-info* (target self))",
        "(allow signal (target self))",
        f"(allow file-read* {' '.join(read)})",
        # "/System" must not be a side door to the data volume.
        '(deny file-read* (subpath "/System/Volumes/Data"))',
        f"(allow file-read-metadata {' '.join(metadata)})",
        f'(allow file-write* (subpath {_sbpl(work)}) (literal "/dev/null"))',
        "(deny network*)",
        "(deny process-fork)",
    ])


def _environment(work: Path) -> dict[str, str]:
    w = str(work)
    return {
        "HOME": w, "TMPDIR": w, "MPLCONFIGDIR": w, "XDG_CACHE_HOME": w, "XDG_CONFIG_HOME": w,
        "PATH": "/usr/bin:/bin", "LANG": "en_US.UTF-8", "MPLBACKEND": "Agg",
    }


def _kill_group(proc: subprocess.Popen) -> None:
    try:
        os.killpg(proc.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass


def _supervise(proc: subprocess.Popen, timeout_sec: float) -> tuple[bool, str, str]:
    """Wait for the child, keeping the first bytes of its output. Returns (timed_out, out, err)."""
    buffers = {proc.stdout: bytearray(), proc.stderr: bytearray()}
    deadline = time.monotonic() + timeout_sec
    timed_out = False
    with selectors.DefaultSelector() as selector:
        for pipe in buffers:
            os.set_blocking(pipe.fileno(), False)
            selector.register(pipe, selectors.EVENT_READ)

        def drain(wait: float) -> None:
            if not selector.get_map():
                time.sleep(wait)
                return
            for key, _ in selector.select(wait):
                chunk = os.read(key.fd, 65536)
                if not chunk:
                    selector.unregister(key.fileobj)
                    continue
                buf = buffers[key.fileobj]
                buf += chunk[: MAX_STREAM_BYTES - len(buf)]

        try:
            while proc.poll() is None:
                if time.monotonic() >= deadline:
                    timed_out = True
                    break
                drain(0.02)
        finally:
            _kill_group(proc)  # also after a normal exit, to reap anything left in the group
            proc.wait()
        # Bounded: something that escaped the group must not be able to hold the pipes open.
        stop = time.monotonic() + 0.5
        while selector.get_map() and time.monotonic() < stop:
            drain(0.02)
    out, err = (buffers[p].decode(errors="replace") for p in (proc.stdout, proc.stderr))
    proc.stdout.close()
    proc.stderr.close()
    return timed_out, out, err


def _open_regular(name: str, dir_fd: int) -> tuple[int, int] | None:
    """Open a file the child produced: no symlinks, FIFOs or hard links. Returns (fd, size)."""
    try:
        fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=dir_fd)
    except OSError:
        return None
    info = os.fstat(fd)
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        os.close(fd)
        return None
    return fd, info.st_size


def _read_message(dir_fd: int) -> str:
    opened = _open_regular("error.txt", dir_fd)
    if opened is None:
        return ""
    with os.fdopen(opened[0], "rb") as f:
        return f.read(4000).decode(errors="replace")


def _collect(dir_fd: int, bodies: list[str], out_dir: Path) -> tuple[str, str, dict[str, str]]:
    """Copy the expected STEP or BREP files out. Returns (error_kind, error, paths)."""
    opened: dict[str, tuple[str, int]] = {}
    try:
        for body in bodies:
            found = None
            for suffix in SUFFIXES:
                entry = _open_regular(f"{body}{suffix}", dir_fd)
                if entry is not None:
                    found = (suffix, *entry)
                    break
            if found is None:
                return "bad_result", f"no regular file was exported for body {body!r}", {}
            suffix, fd, size = found
            opened[body] = (suffix, fd)
            if size > MAX_STEP_BYTES:
                return "too_large", f"export for body {body!r} exceeds {MAX_STEP_BYTES} bytes", {}
            if size == 0:
                return "bad_result", f"export for body {body!r} is empty", {}
        paths = {}
        for body in bodies:
            suffix, fd = opened.pop(body)
            target = out_dir / f"{body}{suffix}"
            with os.fdopen(fd, "rb") as src, open(target, "xb") as dst:
                shutil.copyfileobj(src, dst)
            paths[body] = str(target)
        return "none", "", paths
    finally:
        for _, fd in opened.values():
            os.close(fd)


def _too_large(dir_fd: int, bodies: list[str]) -> bool:
    for body in bodies:
        for suffix in SUFFIXES:
            try:
                info = os.stat(f"{body}{suffix}", dir_fd=dir_fd, follow_symlinks=False)
            except OSError:
                continue
            if stat.S_ISREG(info.st_mode) and info.st_size > MAX_STEP_BYTES:
                return True
    return False


def run_code(code: str, bodies: list[str], out_dir: Path, timeout_sec: float = 60.0) -> ExecutionResult:
    """Execute `code` in an isolated child process and export the shapes it assigns to `result`.

    `result` is one shape when bodies == ["part"], else a dict with exactly the names in `bodies`.
    Exports out_dir/<body>.step, or .brep when STEP does not come back as built.
    Never raises for anything the code does.
    Raises SandboxUnavailable, before running anything, if sandbox-exec cannot be used.
    """
    if not bodies or len(set(bodies)) != len(bodies) or not all(b.isidentifier() for b in bodies):
        raise ValueError(f"body names must be unique identifiers: {bodies!r}")
    _require_sandbox(SANDBOX_EXEC)

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    for body in bodies:  # a stale export must never pass for this run's
        for suffix in SUFFIXES:
            (out_dir / f"{body}{suffix}").unlink(missing_ok=True)

    work = Path(tempfile.mkdtemp(prefix="cadbench-")).resolve()
    # Held from before the child starts, so it cannot redirect us by replacing the directory.
    dir_fd = os.open(work, os.O_RDONLY | os.O_DIRECTORY)
    try:
        code_file = work / "submission.py"
        code_file.write_text(code, encoding="utf-8", errors="replace")
        cpu = max(1, math.ceil(timeout_sec * 2)) + 5  # backstop; OCC may use several cores
        command = [
            SANDBOX_EXEC, "-p", _profile(work),
            os.path.abspath(sys.executable), "-I", "-B", "-X", "utf8", str(CHILD),
            str(work), str(code_file), str(cpu), str(MAX_STEP_BYTES + 4096), *bodies,
        ]
        start = time.monotonic()
        proc = subprocess.Popen(
            command, cwd=work, env=_environment(work), start_new_session=True,
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        timed_out, stdout, stderr = _supervise(proc, timeout_sec)
        runtime_ms = (time.monotonic() - start) * 1000
        status = proc.returncode

        kind, error, paths = "none", "", {}
        if timed_out or status == -signal.SIGXCPU:
            kind, error = "timeout", f"exceeded the time limit of {timeout_sec:g} s"
        elif _too_large(dir_fd, bodies) or status == -signal.SIGXFSZ:
            kind, error = "too_large", f"output exceeds {MAX_STEP_BYTES} bytes"
        elif status < 0:
            kind, error = "crash", f"killed by signal {signal.Signals(-status).name}"
        elif status == 3:
            kind, error = "exception", _read_message(dir_fd) or "the code raised an exception"
        elif status == 4:
            kind, error = "bad_result", _read_message(dir_fd) or "`result` was not usable"
        elif status == 5:
            kind, error = "export", _read_message(dir_fd) or "export round-trip failed"
        elif status != 0:
            kind, error = "crash", f"process exited with status {status}"
        else:
            kind, error, paths = _collect(dir_fd, bodies, out_dir)

        return ExecutionResult(
            ok=kind == "none", error_kind=kind, error=error, bodies=paths,
            stdout=stdout, stderr=stderr, exit_code=status, runtime_ms=runtime_ms,
        )
    finally:
        os.close(dir_fd)
        _remove(work)


def _remove(work: Path) -> None:
    """Delete the run directory, even if the code removed permissions or replaced it."""
    if work.is_symlink() or not work.is_dir():
        work.unlink(missing_ok=True)
        return
    try:
        os.chmod(work, 0o700)
    except OSError:
        pass
    for root, dirs, _ in os.walk(work):
        for d in dirs:
            path = os.path.join(root, d)
            if not os.path.islink(path):
                try:
                    os.chmod(path, 0o700)
                except OSError:
                    pass
    shutil.rmtree(work, ignore_errors=True)
