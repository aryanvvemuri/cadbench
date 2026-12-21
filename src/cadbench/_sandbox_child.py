"""Runs inside sandbox-exec. Executed by path, never imported: it must not import cadbench.

argv: work_dir code_file cpu_seconds max_file_bytes body...

Exit codes: 0 exported, 3 the code raised, 4 bad result. They are hints only: submitted
code shares this process, so the parent checks the exported files itself.
"""

import linecache
import os
import resource
import sys
import traceback

EXIT_EXCEPTION = 3
EXIT_BAD_RESULT = 4
FILENAME = "<submission>"


class BadResult(Exception):
    pass


def finish(status: int, message: str = "") -> None:
    if message:
        try:
            with open("error.txt", "w", errors="replace") as f:
                f.write(message[-4000:])
        except OSError:
            pass
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.flush()
        except Exception:
            pass
    os._exit(status)  # skip atexit hooks and lingering threads left by the code


def describe(exc: BaseException) -> str:
    """Short traceback: only the frames in the submitted code, then the exception."""
    lines = []
    if not isinstance(exc, SyntaxError):
        frames = [f for f in traceback.extract_tb(exc.__traceback__) if f.filename == FILENAME]
        for f in frames[-5:]:
            lines.append(f"line {f.lineno}, in {f.name}: {(f.line or '').strip()}")
    lines.append("".join(traceback.format_exception_only(exc)).strip()[:1500])
    return "\n".join(lines)


def shapes_from(result, bodies, b3d) -> dict:
    if result is None:
        raise BadResult("`result` is missing or None; assign the finished shape(s) to `result`")
    if bodies == ["part"]:
        items = {"part": result}
    else:
        wanted = ", ".join(repr(b) for b in bodies)
        if not isinstance(result, dict):
            raise BadResult(f"`result` must be a dict with keys {wanted}; got {type(result).__name__}")
        if set(result) != set(bodies):
            got = ", ".join(sorted(repr(k) for k in result))
            raise BadResult(f"`result` must have exactly the keys {wanted}; got {got or 'none'}")
        items = result

    shapes = {}
    for name in bodies:
        obj = items[name]
        label = "`result`" if bodies == ["part"] else f"result[{name!r}]"
        if isinstance(obj, b3d.BuildPart):
            obj = obj.part
        if obj is None:
            raise BadResult(f"{label} is empty (None)")
        if not isinstance(obj, b3d.Shape):
            raise BadResult(f"{label} must be a build123d Shape or BuildPart; got {type(obj).__name__}")
        if obj.wrapped is None:
            raise BadResult(f"{label} is an empty shape")
        if not obj.solids():
            raise BadResult(f"{label} contains no solid (only faces, wires or nothing)")
        shapes[name] = obj
    return shapes


def main() -> None:
    work, code_file, cpu, max_bytes, *bodies = sys.argv[1:]
    os.chdir(work)
    cpu, max_bytes = int(cpu), int(max_bytes)
    resource.setrlimit(resource.RLIMIT_CPU, (cpu, cpu + 1))
    resource.setrlimit(resource.RLIMIT_FSIZE, (max_bytes, max_bytes))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    # The user already has processes, so this makes any fork/spawn fail (the profile does too).
    resource.setrlimit(resource.RLIMIT_NPROC, (1, 1))

    with open(code_file, encoding="utf-8") as f:
        code = f.read()

    import build123d as b3d

    try:
        linecache.cache[FILENAME] = (len(code), None, code.splitlines(True), FILENAME)
        namespace = {"__name__": "__main__"}
        exec(compile(code, FILENAME, "exec"), namespace)
        shapes = shapes_from(namespace.get("result"), bodies, b3d)
        for name, shape in shapes.items():
            if b3d.export_step(shape, os.path.join(work, f"{name}.step")) is False:
                raise BadResult(f"STEP export of {name!r} failed")
    except BadResult as exc:
        finish(EXIT_BAD_RESULT, str(exc))
    except BaseException as exc:  # includes SystemExit and KeyboardInterrupt from the code
        finish(EXIT_EXCEPTION, describe(exc))
    finish(0)


if __name__ == "__main__":
    main()
