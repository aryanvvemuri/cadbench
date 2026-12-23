"""No real model calls. Sample transcripts below are hand written.

claude and codex samples follow the documented event formats. The agy samples are GUESSES
built from field names found in the binary (event, init, step_update, step_type, tool_name,
tool_info, text_delta, result); they must be checked against a live run.
"""

import json
from pathlib import Path

import pytest

from cadbench import models


def jsonl(*events) -> str:
    return "\n".join(json.dumps(e) for e in events) + "\n"


# ---------------------------------------------------------------- extract_code
@pytest.mark.parametrize("text, code", [
    ("a\n```python\nx = 1\n```\nb\n```py\nx = 2\n```\n", "x = 2\n"),
    ("```python\nx = 1\n```\n```text\nnot this\n```", "x = 1\n"),
    ("```\ny = 3\n```", "y = 3\n"),
    ("```bash\ny = 3\n```", "y = 3\n"),
    ("```\na\n```\n```\nb\n```", ""),
    ("result = 1\n", "result = 1\n"),
    ("I cannot do that, sorry.", ""),
    ("", ""),
])
def test_extract_code(text, code):
    assert models.extract_code(text) == code


# ---------------------------------------------------------------- claude
CLAUDE_OK = jsonl(
    {"type": "system", "subtype": "init", "model": "claude-x", "tools": [], "claude_code_version": "9.9"},
    {"type": "assistant", "message": {"model": "claude-x-1", "content": [
        {"type": "thinking", "thinking": "hm"}, {"type": "text", "text": "hi"}]}},
    {"type": "rate_limit_event", "rate_limit_info": {"status": "allowed"}},
    {"type": "result", "subtype": "success", "is_error": False, "result": "hi", "usage": {}},
)


def test_parse_claude():
    p = models.parse_claude(CLAUDE_OK)
    assert (p.text, p.model, p.version, p.used_tools, p.finished) == ("hi", "claude-x-1", "9.9", False, True)
    assert not p.unknown and not p.errors


def test_parse_claude_tool_and_unknown():
    p = models.parse_claude(jsonl(
        {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Bash"}]}},
        {"type": "mystery"},
    ))
    assert p.used_tools and p.tools == {"Bash"} and p.unknown == {"mystery"}


# ---------------------------------------------------------------- codex
CODEX_OK = jsonl(
    {"type": "thread.started", "thread_id": "abc-123"},
    {"type": "turn.started"},
    {"type": "item.completed", "item": {"type": "reasoning", "text": "..."}},
    {"type": "item.completed", "item": {"type": "agent_message", "text": "done"}},
    {"type": "turn.completed", "usage": {}},
)


def test_parse_codex():
    p = models.parse_codex(CODEX_OK)
    assert (p.text, p.thread_id, p.used_tools, p.finished) == ("done", "abc-123", False, True)
    assert not p.unknown


@pytest.mark.parametrize("item", ["command_execution", "web_search", "mcp_tool_call", "file_change"])
def test_parse_codex_tools(item):
    p = models.parse_codex(jsonl({"type": "item.started", "item": {"type": item}}))
    assert p.used_tools


def test_parse_codex_failure_and_unknown():
    p = models.parse_codex(jsonl({"type": "turn.failed", "error": {"message": "boom"}},
                                 {"type": "item.completed", "item": {"type": "hologram"}}))
    assert p.errors == ["boom"] and p.unknown == {"item/hologram"} and not p.finished


def test_rollout_gives_model_and_catches_tools(tmp_path, monkeypatch):
    d = tmp_path / "sessions" / "2026" / "12" / "21"
    d.mkdir(parents=True)
    (d / "rollout-x-abc-123.jsonl").write_text(jsonl(
        {"type": "turn_context", "payload": {"model": "gpt-x"}},
        {"type": "response_item", "payload": {"type": "custom_tool_call", "name": "exec"}},
    ))
    monkeypatch.setenv("CODEX_HOME", str(tmp_path))
    p = models.Parsed()
    models.read_rollout("abc-123", p)
    assert p.model == "gpt-x" and p.used_tools


# ---------------------------------------------------------------- agy (guessed format)
def agy_step(step_type, **extra):
    return {"event": "step_update", "step_update": {"step_index": 0, "step_type": step_type, **extra}}


AGY_OK = jsonl(
    {"event": "init", "init": {"model": "gemini-x", "tools": [{"tool_name": "run_command"}]}},
    agy_step("PLANNER_RESPONSE", text_delta="he"),
    {"event": "result", "result": {"status": "SUCCESS", "response": "hello"}},
)


def test_parse_agy():
    p = models.parse_agy(AGY_OK)
    assert (p.text, p.model, p.used_tools, p.finished) == ("hello", "gemini-x", False, True)
    assert not p.unknown


@pytest.mark.parametrize("event", [
    agy_step("CORTEX_STEP_TYPE_RUN_COMMAND"),
    agy_step("PLANNER_RESPONSE", tool_name="view_file"),
    agy_step("PLANNER_RESPONSE", tool_calls=[{"name": "x"}]),
    agy_step("VIEW_FILE"),
])
def test_parse_agy_tools(event):
    assert models.parse_agy(jsonl(event)).used_tools


def test_parse_agy_unknown_and_error():
    p = models.parse_agy(jsonl(agy_step("HOLOGRAM"), {"event": "surprise"},
                               {"event": "result", "result": {"status": "ERROR", "error": "bad"}}))
    assert p.unknown == {"step/HOLOGRAM", "surprise"} and p.errors == ["bad"] and not p.finished


def test_parse_agy_flat_shape():
    p = models.parse_agy(jsonl({"type": "result", "status": "SUCCESS", "response": "r"}))
    assert p.text == "r" and p.finished


# ---------------------------------------------------------------- ask
@pytest.fixture
def fake_cli(tmp_path, monkeypatch):
    seen = {}
    monkeypatch.setattr(models, "RAW_DIR", tmp_path / "raw")
    monkeypatch.setattr(models, "cli_version", lambda provider: "v-test")
    monkeypatch.setenv("CODEX_HOME", str(tmp_path / "codex"))

    def install(stdout, rc=0, stderr="", timed_out=False):
        def run(argv, cwd, stdin_text, timeout, env):
            seen.update(argv=argv, cwd=cwd, stdin=stdin_text, env=env, listing=list(Path(cwd).iterdir()))
            return rc, stdout, stderr, timed_out
        monkeypatch.setattr(models, "_run", run)
        return seen

    return install


def test_ask_claude(fake_cli, monkeypatch):
    monkeypatch.setenv("CLAUDECODE", "1")
    seen = fake_cli(CLAUDE_OK)
    r = models.ask("claude", "--prompt; $(rm)")
    assert (r.text, r.model, r.used_tools, r.error) == ("hi", "claude-x-1", False, "")
    assert seen["stdin"] == "--prompt; $(rm)" and "--prompt; $(rm)" not in seen["argv"]
    assert seen["argv"][seen["argv"].index("--tools") + 1] == ""
    assert seen["listing"] == [] and "CADVerifier" not in seen["cwd"] and "CLAUDECODE" not in seen["env"]
    assert Path(r.raw_path).read_text() == CLAUDE_OK


@pytest.mark.parametrize("provider", ["gpt", "gemini"])
def test_ask_argv_is_restricted(fake_cli, provider):
    seen = fake_cli(CODEX_OK if provider == "gpt" else AGY_OK)
    r = models.ask(provider, "PROMPT", model="m1")
    argv = seen["argv"]
    assert "PROMPT" in argv and seen["stdin"] is None and seen["listing"] == []
    assert not any("dangerously" in a or a == "--trust" for a in argv)
    assert ("read-only" in argv) if provider == "gpt" else ("plan" in argv and "--sandbox" in argv)
    assert r.settings["requested_model"] == "m1" and r.settings["cli_version"] == "v-test"


@pytest.mark.parametrize("stdout, stderr", [
    (jsonl({"type": "result", "subtype": "success", "is_error": True,
            "result": "You've hit your session limit · resets 5pm"}), ""),
    ("", "Error: not logged in. Please run /login"),
    (jsonl({"type": "rate_limit_event", "rate_limit_info": {"status": "rejected"}}), ""),
])
def test_ask_quota(fake_cli, stdout, stderr):
    fake_cli(stdout, rc=1, stderr=stderr)
    with pytest.raises(models.QuotaError):
        models.ask("claude", "p")


def test_ask_plain_failure_is_not_quota(fake_cli):
    fake_cli("", rc=1, stderr="segfault")
    assert models.ask("claude", "p").error == "segfault"


def test_quota_words_in_an_answer_do_not_pause(fake_cli):
    fake_cli(jsonl({"type": "result", "subtype": "success", "result": "# rate limit quota 429"}))
    assert models.ask("claude", "p").error == ""


def test_ask_timeout(fake_cli):
    fake_cli("", rc=-9, timed_out=True)
    assert models.ask("claude", "p", timeout_sec=5).error == "timeout after 5s"


def test_ask_records_unknown_events(fake_cli):
    fake_cli(jsonl({"type": "mystery"}) + CLAUDE_OK)
    assert models.ask("claude", "p").settings["unknown_events"] == "mystery"


def test_cli_lookup_prefers_override_then_path_then_fallback(monkeypatch):
    monkeypatch.setenv("CADBENCH_CODEX_BIN", "/x/codex")
    assert models._find("codex", "/app/codex") == "/x/codex"
    monkeypatch.delenv("CADBENCH_CODEX_BIN")
    monkeypatch.setattr(models.shutil, "which", lambda name: "/bin/" + name)
    assert models._find("codex", "/app/codex") == "/bin/codex"
    monkeypatch.setattr(models.shutil, "which", lambda name: None)
    assert models._find("codex", "/app/codex") == "/app/codex"
    assert models._find("agy") == "agy"
