"""Ask one model one question through its local CLI, with tools off and tool use detected.

Every call starts in a fresh empty temp directory outside the project. No shell is involved.
Parsing status: the `claude` and `codex` event names follow their documented formats; the
`agy` stream-json format is inferred from field names in the binary and is NOT verified.
"""

from __future__ import annotations

import ast
import json
import os
import re
import shutil
import signal
import subprocess
import tempfile
import time
import tomllib
import uuid
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

_CODEX_APP = "/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex"


def _find(name: str, fallback: str = "") -> str:
    """Path of a CLI: CADBENCH_<NAME>_BIN if set, else the one on PATH, else the fallback."""
    return os.environ.get(f"CADBENCH_{name.upper()}_BIN") or shutil.which(name) or fallback or name


CLAUDE = _find("claude")
CODEX = _find("codex", _CODEX_APP)
AGY = _find("agy")
BINARIES = {"claude": CLAUDE, "gpt": CODEX, "gemini": AGY}

RAW_DIR = Path(__file__).resolve().parents[2] / "runs" / "raw"

# Codex features that give the model something to call. Detection still runs if one slips through.
CODEX_DISABLE = (
    "shell_tool", "apps", "plugins", "browser_use", "computer_use",
    "multi_agent", "image_generation", "view_image",
)

# Only ever matched against error output of a failed call, never against a model's answer.
_QUOTA = re.compile(
    r"rate.?limit|quota|usage limit|session limit|weekly limit|hit your .{0,20}limit|too many requests"
    r"|\b429\b|resource.?exhausted|overloaded|\b529\b|out of .{0,20}credits|credit balance|billing"
    r"|unauthori[sz]ed|\b401\b|\b403\b|not (?:logged|signed) in|authentication|invalid api key"
    r"|please (?:run .{0,20})?(?:log|sign) ?in|/login|token (?:has )?expired|ineligibletier",
    re.I,
)


class QuotaError(RuntimeError):
    """Quota, rate limit or sign-in problem: pause the provider, do not score the model."""

    def __init__(self, message: str, raw_path: str = ""):
        super().__init__(message)
        self.raw_path = raw_path


@dataclass
class Reply:
    text: str
    model: str
    settings: dict[str, str] = field(default_factory=dict)
    used_tools: bool = False
    error: str = ""
    raw_path: str = ""


@dataclass
class Parsed:
    """What one CLI's event stream says."""

    text: str = ""
    model: str = ""
    version: str = ""
    used_tools: bool = False
    tools: set[str] = field(default_factory=set)
    unknown: set[str] = field(default_factory=set)
    errors: list[str] = field(default_factory=list)
    finished: bool = False  # a terminal "it worked" event was seen
    thread_id: str = ""

    def tool(self, name: str) -> None:
        self.used_tools = True
        self.tools.add(name)


def _events(stdout: str, p: Parsed):
    for line in stdout.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            d = json.loads(line)
        except ValueError:
            d = None
        if isinstance(d, dict):
            yield d
        else:
            p.unknown.add("non_json_line")


# ---------------------------------------------------------------- claude
def parse_claude(stdout: str) -> Parsed:
    p = Parsed()
    for d in _events(stdout, p):
        kind = d.get("type")
        if kind == "system":
            sub = d.get("subtype", "")
            if sub == "init":
                p.model = p.model or d.get("model", "")
                p.version = d.get("claude_code_version", "")
                if d.get("tools"):  # should be empty with --tools ""
                    p.unknown.add("init_lists_tools:" + "+".join(map(str, d["tools"])))
            elif sub not in ("status", "thinking_tokens"):
                p.unknown.add(f"system/{sub}")
        elif kind in ("assistant", "user"):
            msg = d.get("message") or {}
            if kind == "assistant" and msg.get("model") not in (None, "", "<synthetic>"):
                p.model = msg["model"]
            content = msg.get("content")
            for block in content if isinstance(content, list) else []:
                t = str(block.get("type", ""))
                if "tool" in t:
                    p.tool(str(block.get("name") or t))
                elif t not in ("text", "thinking", "redacted_thinking"):
                    p.unknown.add(f"block/{t}")
        elif kind == "result":
            server = (d.get("usage") or {}).get("server_tool_use") or {}
            for name, count in server.items():
                if isinstance(count, int) and count > 0:
                    p.tool(name)
            if d.get("is_error") or d.get("subtype") != "success":
                p.errors.append(str(d.get("result") or d.get("errors") or d.get("subtype")))
            else:
                p.text = d.get("result") or ""
                p.finished = True
        elif kind == "rate_limit_event":
            info = d.get("rate_limit_info") or {}
            if info.get("status") == "rejected":
                p.errors.append(f"rate limit rejected: {info}")
        elif kind != "stream_event":
            p.unknown.add(str(kind))
    return p


# ---------------------------------------------------------------- codex
_CODEX_TOOL_ITEMS = {
    "command_execution", "file_change", "mcp_tool_call", "collab_tool_call", "web_search", "todo_list",
}
_ROLLOUT_TOOLS = {"function_call", "custom_tool_call", "web_search_call", "local_shell_call", "tool_search_call"}


def parse_codex(stdout: str) -> Parsed:
    p = Parsed()
    for d in _events(stdout, p):
        kind = str(d.get("type", ""))
        if kind == "thread.started":
            p.thread_id = str(d.get("thread_id", ""))
        elif kind.startswith("item."):
            item = d.get("item") or {}
            t = str(item.get("type", ""))
            if t in _CODEX_TOOL_ITEMS or "tool" in t or "search" in t or "command" in t:
                p.tool(t)
            elif t == "agent_message":
                if kind == "item.completed":
                    p.text = item.get("text", "")
            elif t == "error":  # non-fatal notices; fatal ones arrive as turn.failed
                p.errors.append(str(item.get("message", "")))
            elif t != "reasoning":
                p.unknown.add(f"item/{t}")
        elif kind == "turn.completed":
            p.finished = True
        elif kind in ("turn.failed", "error"):
            err = d.get("error")
            msg = err.get("message") if isinstance(err, dict) else err
            p.errors.append(str(msg or d.get("message") or kind))
        elif kind != "turn.started":
            p.unknown.add(kind)
    return p


def read_rollout(thread_id: str, p: Parsed) -> None:
    """The --json stream names no model; codex's own session file does."""
    if not re.fullmatch(r"[0-9A-Za-z-]+", thread_id):
        return
    home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    for path in home.glob(f"sessions/*/*/*/rollout-*{thread_id}.jsonl"):
        for d in _events(path.read_text(errors="replace"), Parsed()):
            payload = d.get("payload") or {}
            if d.get("type") == "turn_context":
                p.model = payload.get("model") or p.model
            elif d.get("type") == "response_item" and payload.get("type") in _ROLLOUT_TOOLS:
                p.tool(str(payload.get("name") or payload["type"]))


# ---------------------------------------------------------------- agy (format inferred, unverified)
_AGY_PLAIN_STEPS = {
    "", "user_input", "planner_response", "agent_response", "model_response", "response", "text",
    "thinking", "checkpoint", "conversation_history", "system_message", "ephemeral_message",
}
_AGY_TOOL_STEP = re.compile(
    r"tool|command|code_action|search|view_|list_dir|grep|find|browser|mcp|write|read|edit|file|subagent"
)
_AGY_TOOL_KEYS = ("tool_name", "tool_info", "tool_call", "tool_calls")


def _walk(value):
    if isinstance(value, dict):
        yield value  # "tools" is an inventory of what is available, not a use
        value = [v for k, v in value.items() if k != "tools"]
    if isinstance(value, list):
        for v in value:
            yield from _walk(v)


def parse_agy(stdout: str) -> Parsed:
    p = Parsed()
    deltas: list[str] = []
    for d in _events(stdout, p):
        kind = str(d.get("event") or d.get("type") or ("result" if "response" in d else ""))
        body = d.get(kind) if isinstance(d.get(kind), dict) else d
        for node in _walk(d):
            for key in _AGY_TOOL_KEYS:
                if node.get(key):
                    p.tool(str(node.get("tool_name") or key))
        if kind == "init":
            p.model = body.get("model") or d.get("model") or p.model
        elif kind == "step_update":
            step = str(body.get("step_type") or "")
            norm = re.sub(r"^(cortex_)?step_type_", "", step.lower())
            if norm not in _AGY_PLAIN_STEPS:
                if _AGY_TOOL_STEP.search(norm):
                    p.tool(step)
                else:
                    p.unknown.add(f"step/{step}")
            if isinstance(body.get("text_delta"), str):
                deltas.append(body["text_delta"])
        elif kind == "result":
            p.model = body.get("model") or p.model
            status = str(body.get("status", "")).upper()
            stop = str(body.get("stop_reason", ""))
            if body.get("error") or status not in ("", "SUCCESS") or stop in ("print_timeout", "interrupted", "error"):
                p.errors.append(str(body.get("error") or stop or status))
            else:
                p.finished = True
            p.text = body.get("response") or ""
        else:
            p.unknown.add(kind or "untyped")
    p.text = p.text or "".join(deltas)
    return p


# ---------------------------------------------------------------- invocation
def build_argv(provider: str, prompt: str, model: str | None, workdir: str, aux: str,
               timeout_sec: float = 900) -> tuple[list[str], str | None, dict[str, str]]:
    """Return (argv, stdin text or None for /dev/null, settings to record)."""
    if provider == "claude":
        argv = [CLAUDE, "-p", "--tools", "", "--safe-mode", "--no-session-persistence",
                "--strict-mcp-config", "--disable-slash-commands",
                "--output-format", "stream-json", "--verbose"]
        if model:
            argv += ["--model", model]
        return argv, prompt, {"tools": "none", "safe_mode": "true"}

    if provider == "gpt":
        config = _codex_config()
        model = model or config.get("model")
        effort = config.get("model_reasoning_effort")
        settings = {"sandbox": "read-only", "disabled": ",".join(CODEX_DISABLE)}
        argv = [CODEX, "exec", "--sandbox", "read-only", "--skip-git-repo-check", "--json",
                "--ignore-user-config", "--ignore-rules", "--no-subagents",
                "-c", 'web_search="disabled"']
        for feature in CODEX_DISABLE:
            argv += ["--disable", feature]
        if effort:
            argv += ["-c", f'model_reasoning_effort="{effort}"']
            settings["effort"] = str(effort)
        if model:
            argv += ["-m", model]
        argv += ["-C", workdir, "-o", str(Path(aux) / "last.txt"), "--", prompt]
        return argv, None, settings

    if provider == "gemini":
        argv = [AGY, "-p", prompt, "--mode", "plan", "--sandbox", "--no-server",
                "--disable-slash-commands", "--output-format", "stream-json",
                "--print-timeout", f"{int(timeout_sec)}s", "--log-file", str(Path(aux) / "agy.log")]
        if model:
            argv += ["--model", model]
        return argv, None, {"mode": "plan", "sandbox": "true"}

    raise ValueError(f"unknown provider {provider!r}")


def _codex_config() -> dict:
    """--ignore-user-config also drops the chosen model, so carry it (and the effort) over."""
    home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    try:
        return tomllib.loads((home / "config.toml").read_text())
    except (OSError, ValueError):
        return {}


def _env(provider: str) -> dict[str, str]:
    env = dict(os.environ)
    if provider == "claude":  # do not inherit the settings of a surrounding Claude Code session
        keep = {"CLAUDE_CODE_OAUTH_TOKEN", "CLAUDE_CONFIG_DIR"}
        for k in list(env):
            if (k == "CLAUDECODE" or k.startswith("CLAUDE_")) and k not in keep:
                del env[k]
    return env


def _run(argv: list[str], cwd: str, stdin_text: str | None, timeout: float,
         env: dict[str, str]) -> tuple[int, str, str, bool]:
    """(return code, stdout, stderr, timed out). Kills the whole process group on timeout."""
    proc = subprocess.Popen(
        argv, cwd=cwd, env=env, start_new_session=True, text=True, errors="replace",
        stdin=subprocess.DEVNULL if stdin_text is None else subprocess.PIPE,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    try:
        out, err = proc.communicate(stdin_text, timeout=timeout)
        return proc.returncode, out, err, False
    except subprocess.TimeoutExpired:
        _kill(proc)
        out, err = proc.communicate()
        return proc.returncode, out, err, True
    except BaseException:
        _kill(proc)
        raise


def _kill(proc: subprocess.Popen) -> None:
    try:
        os.killpg(proc.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        proc.kill()


@lru_cache(maxsize=None)
def cli_version(provider: str) -> str:
    try:
        p = subprocess.run([BINARIES[provider], "--version"], capture_output=True, text=True,
                           timeout=30, stdin=subprocess.DEVNULL)
        return p.stdout.strip() or "unknown"
    except (OSError, subprocess.TimeoutExpired):
        return "unknown"


PARSERS = {"claude": parse_claude, "gpt": parse_codex, "gemini": parse_agy}


def ask(provider: str, prompt: str, model: str | None = None, timeout_sec: float = 900) -> Reply:
    with tempfile.TemporaryDirectory(prefix="cadbench-cwd-") as work, \
            tempfile.TemporaryDirectory(prefix="cadbench-aux-") as aux:
        argv, stdin_text, settings = build_argv(provider, prompt, model, work, aux, timeout_sec)
        # agy enforces --print-timeout itself; give it a moment to report before killing it.
        grace = 30 if provider == "gemini" else 0
        rc, out, err, timed_out = _run(argv, work, stdin_text, timeout_sec + grace, _env(provider))

        RAW_DIR.mkdir(parents=True, exist_ok=True)
        raw = RAW_DIR / f"{provider}-{time.strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}.jsonl"
        raw.write_text(out)
        if err:
            raw.with_suffix(".stderr").write_text(err)

        p = PARSERS[provider](out)
        if provider == "gpt":
            read_rollout(p.thread_id, p)
            last = Path(aux) / "last.txt"
            if last.is_file():
                p.text = last.read_text(errors="replace") or p.text
        if provider == "gemini" and not p.model:
            log = Path(aux) / "agy.log"
            if log.is_file():
                found = re.findall(r'model="([^"]+)"', log.read_text(errors="replace"))
                p.model = found[-1] if found else ""

    error = ""
    if timed_out:
        error = f"timeout after {timeout_sec}s"
    elif rc != 0 or not p.finished:
        error = "; ".join(p.errors) or err.strip()[-2000:] or f"no final result (exit {rc})"
    elif not p.text.strip():
        error = "empty reply"
    if error and _QUOTA.search("\n".join([error, *p.errors, err[-4000:]])):
        raise QuotaError(f"{provider}: {error[:500]}", str(raw))

    settings["cli_version"] = p.version or cli_version(provider)
    if model:
        settings["requested_model"] = model
    if p.tools:
        settings["tool_events"] = ",".join(sorted(p.tools))
    if p.unknown:
        settings["unknown_events"] = ",".join(sorted(p.unknown))
    reported = p.model
    if not reported:
        settings["model_not_reported"] = "true"
        reported = model or "unknown"
    return Reply(text=p.text, model=reported, settings=settings, used_tools=p.used_tools,
                 error=error, raw_path=str(raw))


# ---------------------------------------------------------------- reply -> code
_FENCE = re.compile(r"^[ \t]*```([^\n`]*)\n(.*?)^[ \t]*```[ \t]*$", re.M | re.S)


def extract_code(text: str) -> str:
    """Last fenced python block, else the only fenced block, else the whole text if it is Python."""
    blocks = _FENCE.findall(text)
    python = [body for lang, body in blocks if lang.strip().lower() in ("python", "py", "python3")]
    if python:
        return python[-1]
    if blocks:
        return blocks[0][1] if len(blocks) == 1 else ""
    if not text.strip():
        return ""
    try:
        ast.parse(text)
    except (SyntaxError, ValueError):
        return ""
    return text
