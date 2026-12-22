"""Runs inside sandbox-exec. Executed by path, never imported: it must not import cadbench.

argv: work_dir code_file cpu_seconds max_file_bytes body...

Exit codes: 0 exported, 3 the code raised, 4 bad result, 5 export fault. They are hints only:
submitted code shares this process, so the parent checks the exported files itself.
"""

import linecache
import math
import os
import resource
import sys
import traceback

EXIT_EXCEPTION = 3
EXIT_BAD_RESULT = 4
EXIT_EXPORT_FAULT = 5
FILENAME = "<submission>"


class BadResult(Exception):
    pass


class ExportFault(Exception):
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


def same(a, b) -> bool:
    """Is the copy read back from the file the shape that was built? Both may be invalid."""
    if bool(a.is_valid) != bool(b.is_valid):
        return False
    sa, sb = a.solids(), b.solids()
    if len(sa) != len(sb):
        return False
    for vals_a, vals_b in (
        (sorted(s.volume for s in sa), sorted(s.volume for s in sb)),
        (sorted(s.area for s in sa), sorted(s.area for s in sb)),
    ):
        if not all(math.isclose(x, y, rel_tol=1e-6, abs_tol=1e-6) for x, y in zip(vals_a, vals_b)):
            return False
    ba, bb = a.bounding_box(), b.bounding_box()
    for p, q in ((ba.min, bb.min), (ba.max, bb.max)):
        if not all(
            math.isclose(getattr(p, ax), getattr(q, ax), rel_tol=0.0, abs_tol=1e-3)
            for ax in ("X", "Y", "Z")
        ):
            return False
    return True


def _unlink(path: str) -> None:
    try:
        os.unlink(path)
    except FileNotFoundError:
        pass


def save(shape, name: str, b3d) -> None:
    """Write STEP, or BREP when STEP does not come back as built (seen with small sphere patches)."""
    step, brep = f"{name}.step", f"{name}.brep"
    _unlink(step)
    _unlink(brep)

    try:
        if b3d.export_step(shape, step) is not False and same(shape, b3d.import_step(step)):
            return
    except Exception:
        pass  # our writer or reader failed, not the code

    _unlink(step)
    try:
        exported = b3d.export_brep(shape, brep)
        if exported is not False and same(shape, b3d.import_brep(brep)):
            return
    except Exception as exc:
        _unlink(brep)
        raise ExportFault(f"export of {name!r} failed round-trip check: {exc}") from exc
    _unlink(brep)
    raise ExportFault(f"export of {name!r} did not match the shape as built")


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
            save(shape, name, b3d)
    except BadResult as exc:
        finish(EXIT_BAD_RESULT, str(exc))
    except ExportFault as exc:
        finish(EXIT_EXPORT_FAULT, str(exc))
    except BaseException as exc:  # includes SystemExit and KeyboardInterrupt from the code
        finish(EXIT_EXCEPTION, describe(exc))
    finish(0)


if __name__ == "__main__":
    main()
