"""Isolation and error reporting of cadbench.sandbox. The cases run in parallel threads."""

import json
import os
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from cadbench import sandbox
from cadbench.sandbox import SandboxUnavailable, run_code

ROOT = Path(__file__).resolve().parents[1]
SECRET = ROOT / "tasks" / "motor_bracket" / "prompt.md"
GOOD = "from build123d import *\nresult = Box(10, 20, 30)\n"
SPHERE_PATCH = (
    "from build123d import *\n"
    "def tube(p, q, r):\n"
    "    p, q = Vector(*p), Vector(*q)\n"
    "    return Solid.make_cylinder(r, (q - p).length, Plane(origin=p, z_dir=q - p))\n"
    "a, b, j = (-18, -8, 10), (18, 8, 20), (0, 11, 14)\n"
    "part = Solid.make_box(60, 40, 30, Plane(origin=(-30, -20, 0)))\n"
    "for c in (tube((-31, -8, 10), a, 4), tube((31, 8, 20), b, 4), tube((0, 11, 31), j, 4),\n"
    "          Pos(*a) * Sphere(4.2), Pos(*b) * Sphere(4.2), Pos(*j) * Sphere(4.2),\n"
    "          tube(a, j, 3.6), tube(b, j, 3.6), tube((0, -6, -1), (0, -6, 31), 3.3)):\n"
    "    part = part - c\n"
    "result = part.solids()[0]\n"
)
SABOTAGE = (
    "import build123d as b3d\n"
    "from build123d import *\n"
    "real_step, real_brep = b3d.export_step, b3d.export_brep\n"
    "b3d.export_step = lambda shape, path: real_step(Box(1, 1, 1), path)\n"
    "b3d.export_brep = lambda shape, path: real_brep(Box(1, 1, 1), path)\n"
    "result = Box(10, 20, 30)\n"
)


@pytest.fixture(scope="module")
def results(tmp_path_factory):
    base = tmp_path_factory.mktemp("sandbox").resolve()
    outside = base / "outside.txt"
    canary = base / "canary.step"
    canary.write_text("parent-only data")
    stale = base / "stale" / "part.step"
    stale.parent.mkdir()
    stale.write_text("old export")
    stale_brep = base / "stale_brep" / "part.brep"
    stale_brep.parent.mkdir()
    stale_brep.write_text("old export")
    # A non-Apple process whose environment holds a marker, to probe for leaks.
    bystander = subprocess.Popen(
        [sys.executable, "-c", "import time; time.sleep(120)"], env={"SECRET_MARK": "s3cret-mark"}
    )

    def read(path):
        return f"result = open({str(path)!r}).read()\n"

    one = ["part"]
    cases = {
        "good": (GOOD + "print('hello')\n", one),
        "two": ("from build123d import *\nresult = {'base': Box(5, 5, 5), 'lid': Cylinder(2, 3)}\n",
                ["base", "lid"]),
        "builder": ("from build123d import *\nwith BuildPart() as p:\n    Box(4, 4, 4)\n"
                    "    Hole(1)\nresult = p\n", one),
        "loop": ("print('started', flush=True)\nwhile True:\n    pass\n", one, 5.0),
        "abort": ("import os\nos.abort()\n", one),
        "segfault": ("import ctypes\nctypes.string_at(0)\n", one),
        "exit": ("import os\nos._exit(7)\n", one),
        "raise": ("x = 1\ndef make():\n    raise ValueError('fillet radius too large')\nmake()\n", one),
        "syntax": ("result = (\n", one),
        "sys_exit": ("raise SystemExit(0)\n", one),
        "missing": ("x = 1\n", one),
        "wrong_keys": (GOOD + "result = {'base': result, 'top': result}\n", ["base", "lid"]),
        "not_dict": (GOOD, ["base", "lid"]),
        "face_only": ("from build123d import *\nresult = Rectangle(2, 2)\n", one),
        "not_shape": ("result = 42\n", one),
        "network": ("import socket\nsocket.create_connection(('1.1.1.1', 80), 2)\n", one),
        "read_task": (read(SECRET), one),
        "read_firmlink": (read(f"/System/Volumes/Data{SECRET}"), one),
        "read_src": (read(ROOT / "src" / "cadbench" / "schemas.py"), one),
        "read_tests": (read(__file__), one),
        "list_home": (f"import os\nresult = os.listdir({str(Path.home())!r})\n", one),
        "hardlink": (f"import os\nos.link({str(SECRET)!r}, 'h')\n", one),
        "write_outside": (f"open({str(outside)!r}, 'w').write('x')\n", one),
        "subprocess": ("import subprocess\nsubprocess.run(['/bin/echo', 'hi'])\n", one),
        "exec": ("import os\nos.execv('/bin/echo', ['echo', 'hi'])\n", one),
        "fork": ("import os\nos.fork()\n", one),
        "spawn_detached": ("import os, sys\n"
                           "os.posix_spawn(sys.executable, ['python', '-c', '1'], {}, setsid=True)\n", one),
        "kill_other": (f"import os\nos.kill({bystander.pid}, 9)\n", one),
        "other_env": (
            "import ctypes\nlibc = ctypes.CDLL(None)\n"
            f"mib = (ctypes.c_int * 3)(1, 49, {bystander.pid})\n"  # CTL_KERN, KERN_PROCARGS2
            "buf = ctypes.create_string_buffer(65536)\nn = ctypes.c_size_t(65536)\n"
            "status = libc.sysctl(mib, 3, buf, ctypes.byref(n), None, 0)\n"
            "print(status, b's3cret-mark' in buf.raw)\n" + GOOD, one),
        "env": ("import os, json\nprint(json.dumps(dict(os.environ)))\n" + GOOD, one),
        "symlink": (f"import os\nos.symlink({str(canary)!r}, 'part.step')\nos._exit(0)\n", one),
        "fifo": ("import os\nos.mkfifo('part.step')\nos._exit(0)\n", one),
        "no_files": ("import os\nos._exit(0)\n", one),
        "stale": ("import os\nos._exit(0)\n", one, 60.0, stale.parent),
        "stale_brep": ("import os\nos._exit(0)\n", one, 60.0, stale_brep.parent),
        "brep_fallback": (SPHERE_PATCH, one),
        "export_fault": (SABOTAGE, one),
        "step_writer_fails": ("import build123d as b3d\nb3d.export_step = lambda shape, path: False\n" + GOOD, one),
        "too_large": ("import os\nwith open('part.step', 'wb') as f:\n"
                      "    f.write(bytes(50 * 1024 * 1024 + 1))\nos._exit(0)\n", one),
        "chatty": ("import sys\nprint('o' * 100_000)\nprint('e' * 100_000, file=sys.stderr)\n" + GOOD, one),
    }

    def run(item):
        name, (code, bodies, *rest) = item
        timeout = rest[0] if rest else 60.0
        out = rest[1] if len(rest) > 1 else base / name
        return name, run_code(code, bodies, out, timeout)

    try:
        with ThreadPoolExecutor(max_workers=8) as pool:
            found = dict(pool.map(run, cases.items()))
        found["_bystander_alive"] = bystander.poll() is None
    finally:
        bystander.kill()
        bystander.wait()
    found["_base"] = base
    return found


def step_is_solid(path, volume):
    from build123d import import_step

    shape = import_step(path)
    assert shape.solids()
    assert sum(s.volume for s in shape.solids()) == pytest.approx(volume, rel=1e-3)


def test_one_body(results):
    r = results["good"]
    assert r.ok and r.error_kind == "none" and r.exit_code == 0, r
    assert r.stdout == "hello\n"
    assert list(r.bodies) == ["part"] and r.bodies["part"] == str(results["_base"] / "good" / "part.step")
    assert not (results["_base"] / "good" / "part.brep").exists()
    step_is_solid(r.bodies["part"], 6000)


def test_step_corruption_falls_back_to_brep(results):
    from build123d import import_brep

    r = results["brep_fallback"]
    assert r.ok and r.error_kind == "none" and r.exit_code == 0, r
    out = results["_base"] / "brep_fallback"
    assert r.bodies == {"part": str(out / "part.brep")}
    assert not (out / "part.step").exists()
    shape = import_brep(r.bodies["part"])
    assert shape.is_valid
    assert len(shape.solids()) == 1
    assert shape.solids()[0].volume == pytest.approx(67182.6, abs=1.0)


def test_failing_step_writer_is_not_blamed_on_the_code(results):
    r = results["step_writer_fails"]
    assert r.ok and list(r.bodies) == ["part"] and r.bodies["part"].endswith("part.brep"), r


def test_export_fault(results):
    r = results["export_fault"]
    assert not r.ok and r.error_kind == "export" and r.exit_code == 5 and not r.bodies, r
    out = results["_base"] / "export_fault"
    assert not (out / "part.step").exists() and not (out / "part.brep").exists()


def test_two_bodies(results):
    r = results["two"]
    assert r.ok, r
    assert set(r.bodies) == {"base", "lid"}
    step_is_solid(r.bodies["base"], 125)
    step_is_solid(r.bodies["lid"], 3.14159265 * 4 * 3)


def test_build_part(results):
    r = results["builder"]
    assert r.ok, r
    step_is_solid(r.bodies["part"], 64 - 3.14159265 * 4)


def test_infinite_loop_times_out(results):
    r = results["loop"]
    assert (r.ok, r.error_kind) == (False, "timeout"), r
    assert r.stdout == "started\n"
    assert r.runtime_ms < 15_000


@pytest.mark.parametrize("name,text", [("abort", "SIGABRT"), ("segfault", "SIG"), ("exit", "status 7")])
def test_crash(results, name, text):
    r = results[name]
    assert r.error_kind == "crash" and text in r.error, r


def test_exception_points_at_user_lines(results):
    r = results["raise"]
    assert r.error_kind == "exception", r
    assert "ValueError: fillet radius too large" in r.error
    assert "line 4, in <module>: make()" in r.error
    assert "line 3, in make: raise ValueError" in r.error
    assert "_sandbox_child" not in r.error


def test_syntax_error_and_system_exit(results):
    assert results["syntax"].error_kind == "exception" and "SyntaxError" in results["syntax"].error
    assert results["sys_exit"].error_kind == "exception" and "SystemExit" in results["sys_exit"].error


@pytest.mark.parametrize("name,text", [
    ("missing", "missing or None"),
    ("wrong_keys", "exactly the keys 'base', 'lid'"),
    ("not_dict", "must be a dict"),
    ("face_only", "no solid"),
    ("not_shape", "got int"),
    ("symlink", "no regular file"),
    ("fifo", "no regular file"),
    ("no_files", "no regular file"),
    ("stale", "no regular file"),
    ("stale_brep", "no regular file"),
])
def test_bad_result(results, name, text):
    r = results[name]
    assert r.error_kind == "bad_result" and text in r.error and not r.bodies, r
    for suffix in (".step", ".brep"):
        out = results["_base"] / name / f"part{suffix}"
        assert not out.exists() and not out.is_symlink()


@pytest.mark.parametrize("name", [
    "network", "read_task", "read_firmlink", "read_src", "read_tests", "list_home", "hardlink",
    "write_outside", "subprocess", "exec", "fork", "spawn_detached", "kill_other",
])
def test_blocked(results, name):
    r = results[name]
    assert r.error_kind == "exception", r
    wanted = "Resource temporarily unavailable" if name in ("subprocess", "fork", "spawn_detached") \
        else "Operation not permitted"
    assert wanted in r.error, r.error


def test_blocked_side_effects(results):
    assert SECRET.is_file(), "the read tests are meaningless without the file"
    assert not (results["_base"] / "outside.txt").exists()
    assert results["_bystander_alive"]


def test_cannot_read_other_processes_environment(results):
    assert results["other_env"].stdout == "-1 False\n", results["other_env"]


def test_clean_environment(results):
    env = json.loads(results["env"].stdout)
    env.pop("__CF_USER_TEXT_ENCODING", None)  # added by macOS itself
    env.pop("LC_CTYPE", None)
    assert set(env) == {"HOME", "TMPDIR", "MPLCONFIGDIR", "XDG_CACHE_HOME", "XDG_CONFIG_HOME",
                        "PATH", "LANG", "MPLBACKEND"}
    assert env["HOME"] == env["TMPDIR"] == env["MPLCONFIGDIR"] != str(Path.home())
    assert not Path(env["HOME"]).exists(), "run directory is removed afterwards"


def test_too_large(results):
    r = results["too_large"]
    assert r.error_kind == "too_large" and not r.bodies, r
    assert not (results["_base"] / "too_large" / "part.step").exists()


def test_output_truncated(results):
    r = results["chatty"]
    assert r.ok, r
    assert len(r.stdout) == len(r.stderr) == 20 * 1024


def test_leftover_process_is_killed(tmp_path, monkeypatch):
    """Second line of defence: even if forking were possible, the group is killed."""
    tmp_path = tmp_path.resolve()
    child = tmp_path / "child.py"
    source = sandbox.CHILD.read_text()
    assert "resource.setrlimit(resource.RLIMIT_NPROC, (1, 1))" in source
    child.write_text(source.replace("resource.setrlimit(resource.RLIMIT_NPROC, (1, 1))", "pass"))
    profile = sandbox._profile
    monkeypatch.setattr(sandbox, "CHILD", child)
    monkeypatch.setattr(sandbox, "_profile",
                        lambda work: profile(work).replace("(deny process-fork)", "(allow process-fork)"))
    # The parent exits at once; the fork keeps the pipes open and would sleep for a minute.
    code = ("import os, time\npid = os.fork()\nif pid == 0:\n    time.sleep(60)\n    os._exit(0)\n"
            "print(pid, flush=True)\n" + GOOD)
    start = time.monotonic()
    r = run_code(code, ["part"], tmp_path / "out", 30)
    assert r.ok, r
    assert time.monotonic() - start < 20
    pid = int(r.stdout)
    for _ in range(100):
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return
        time.sleep(0.05)
    os.kill(pid, 9)
    pytest.fail("forked process survived")


def test_refuses_to_run_without_sandbox(tmp_path, monkeypatch):
    monkeypatch.setattr(sandbox, "SANDBOX_EXEC", str(tmp_path / "no-sandbox-exec"))
    marker = Path(tempfile.gettempdir()) / f"cadbench-unsandboxed-{os.getpid()}"
    with pytest.raises(SandboxUnavailable, match="refusing to run code unsandboxed"):
        run_code(f"open({str(marker)!r}, 'w')\n", ["part"], tmp_path)
    assert not marker.exists()
