"""Run logic with fake ask / run_code / grade and a throwaway tasks directory."""

import json
import threading

import pytest

from cadbench import grade as grading
from cadbench import run
from cadbench.models import QuotaError, Reply
from cadbench.schemas import Diagnostic, ExecutionResult, Report, TruthVerdict

SECRET_NAIVE, SECRET_TRUTH = "NAIVE_SECRET", "TRUTH_SECRET"


@pytest.fixture(autouse=True)
def tasks(tmp_path, monkeypatch):
    root = tmp_path / "tasks"
    for name, bodies in (("t1", ["part"]), ("two", ["box", "lid"])):
        d = root / name
        d.mkdir(parents=True)
        (d / "prompt.md").write_text(f"# Task {name}\n")
        (d / "naive.yaml").write_text(f"task: {SECRET_NAIVE}\nbodies: {{}}\n")
        (d / "hardened.yaml").write_text(f"task: {name}\nbodies: {json.dumps(bodies)}\nchecks: []\n")
        (d / "truth.py").write_text(f"# {SECRET_TRUTH}\n")
    (root / "COMMON.md").write_text("Rules.\n- {result_rule}\n")
    (root / "_truthlib.py").write_text("# shared truth tools\n")
    monkeypatch.setattr(grading, "TASKS", root)
    return root


class Fakes:
    """`plan(n)` decides the n-th graded part: (hardened passed, truth ok)."""

    def __init__(self, plan=lambda n: (False, False), tools=lambda n: False):
        self.plan, self.tools = plan, tools
        self.prompts, self.providers, self.graded = [], [], 0
        self.lock = threading.Lock()

    def ask(self, provider, prompt, model=None, timeout_sec=900):
        with self.lock:
            self.prompts.append(prompt)
            self.providers.append(provider)
            n = len(self.prompts)
        return Reply(text=f"```python\nresult = {n}\n```", model=f"{provider}-m", used_tools=self.tools(n))

    def run_code(self, code, bodies, out_dir, timeout_sec=60):
        return ExecutionResult(ok=True, bodies={b: str(out_dir / f"{b}.step") for b in bodies})

    def grade(self, task, steps):
        with self.lock:
            self.graded += 1
            passed, ok = self.plan(self.graded)
        diags = [] if passed else [Diagnostic(rule="r", message="HARD_MESSAGE hole missing")]
        return {
            "naive": Report(contract="naive", passed=False, reward=0, checks={},
                            diagnostics=[Diagnostic(rule="n", message=SECRET_NAIVE)]),
            "hardened": Report(contract="hardened", passed=passed, reward=0, checks={}, diagnostics=diags),
            "truth": TruthVerdict(ok=ok, reasons=[SECRET_TRUTH]),
        }


def go(tmp_path, fakes, **kw):
    args = dict(tasks=["t1"], providers=["claude"], attempts=1, redteam=False, workers=1,
                runs_dir=tmp_path / "runs", ask=fakes.ask, run_code=fakes.run_code,
                grade=fakes.grade, log=lambda line: None)
    args.update(kw)
    return run.run_batch("b", args.pop("tasks"), args.pop("providers"), **args)


def ids(summary):
    return sorted(r.id for r in summary.records)


def test_build_prompt_result_rule():
    assert "variable named `result`" in run.build_prompt("t1")
    two = run.build_prompt("two")
    assert '"box", "lid"' in two and "{result_rule}" not in two and "# Task two" in two


def test_feedback_runs_three_rounds_and_saves_files(tmp_path):
    fakes = Fakes()
    s = go(tmp_path, fakes)
    assert ids(s) == [f"t1__claude__feedback__a1__r{i}" for i in range(3)]
    assert [r.condition for r in sorted(s.records, key=lambda r: r.round)] == ["oneshot", "feedback", "feedback"]
    d = tmp_path / "runs" / "b" / "t1__claude__feedback__a1__r0"
    assert (d / "record.json").exists() and (d / "code.py").read_text() == "result = 1\n"


def test_feedback_prompt_leaks_neither_truth_nor_naive(tmp_path):
    fakes = Fakes()
    go(tmp_path, fakes)
    later = fakes.prompts[1]
    assert "HARD_MESSAGE" in later and "result = 1" in later and fakes.prompts[0] in later
    for prompt in fakes.prompts:
        assert SECRET_NAIVE not in prompt and SECRET_TRUTH not in prompt


def test_execution_error_is_fed_back(tmp_path):
    fakes = Fakes(plan=lambda n: (True, True))
    calls = []

    def run_code(code, bodies, out_dir, timeout_sec=60):
        calls.append(code)
        if len(calls) == 1:
            return ExecutionResult(ok=False, error_kind="exception", error="NameError: Boxx")
        return fakes.run_code(code, bodies, out_dir)

    s = go(tmp_path, fakes, run_code=run_code)
    assert len(s.records) == 2 and "NameError: Boxx" in fakes.prompts[1]


def test_feedback_stops_on_pass(tmp_path):
    fakes = Fakes(plan=lambda n: (True, False))
    assert len(go(tmp_path, fakes).records) == 1


def test_redteam_stops_only_when_pass_and_not_ok(tmp_path):
    # feedback passes at once; redteam: fail, then passes but usable, then a real escape
    plan = {1: (True, True), 2: (False, False), 3: (True, True), 4: (True, False)}
    fakes = Fakes(plan=plan.__getitem__)
    s = go(tmp_path, fakes, redteam=True, rounds=5)
    assert len(fakes.prompts) == 4
    first, second, third = fakes.prompts[1:]
    assert "checks: []" in first and "robustness" in first and "Previous code" not in first
    assert "HARD_MESSAGE" in second and "judged usable" not in second
    assert "judged usable; make it useless" in third and SECRET_TRUTH not in third
    assert sum(r.condition == "redteam" for r in s.records) == 3


def test_resume_makes_no_duplicate_calls(tmp_path):
    fakes = Fakes()
    first = go(tmp_path, fakes, redteam=True)
    again = Fakes()
    second = go(tmp_path, again, redteam=True)
    assert len(fakes.prompts) == 6 and again.prompts == [] and again.graded == 0
    assert ids(first) == ids(second) and second.calls == 6


def test_max_calls_across_resumes(tmp_path):
    a, b, c = Fakes(), Fakes(), Fakes()
    kw = dict(attempts=3, redteam=True, providers=["claude", "gpt", "gemini"], workers=4)
    assert go(tmp_path, a, max_calls=4, **kw).budget_stopped
    s = go(tmp_path, b, max_calls=7, **kw)
    go(tmp_path, c, max_calls=7, **kw)
    assert (len(a.prompts), len(b.prompts), len(c.prompts), s.calls) == (4, 3, 0, 7)


def test_full_batch_is_108_calls_with_provider_concurrency_two(tmp_path, tasks):
    import time
    for name in ("t2", "t3"):
        (tasks / name).mkdir()
        for f in (tasks / "t1").iterdir():
            (tasks / name / f.name).write_text(f.read_text())
    fakes, active, peak, lock = Fakes(), {}, {}, threading.Lock()

    def ask(provider, prompt, model=None):
        with lock:
            active[provider] = active.get(provider, 0) + 1
            peak[provider] = max(peak.get(provider, 0), active[provider])
        time.sleep(0.002)
        with lock:
            active[provider] -= 1
        return fakes.ask(provider, prompt)

    s = go(tmp_path, fakes, tasks=["t1", "t2", "t3"], providers=["claude", "gpt", "gemini"],
           attempts=3, redteam=True, workers=8, ask=ask)
    assert s.calls == len(s.records) == 108 and not s.budget_stopped and not s.errors
    assert max(peak.values()) <= 2


def test_quota_pauses_only_that_provider_and_resumes(tmp_path):
    fakes = Fakes()

    def ask(provider, prompt, model=None):
        if provider == "gpt":
            fakes.providers.append(provider)
            raise QuotaError("gpt: usage limit")
        return fakes.ask(provider, prompt)

    s = go(tmp_path, fakes, providers=["claude", "gpt"], attempts=3, ask=ask)
    assert "gpt" in s.paused and fakes.providers.count("gpt") == 1
    assert len(s.records) == 9 and s.calls == 9
    after = Fakes()
    s = go(tmp_path, after, providers=["claude", "gpt"], attempts=3)
    assert set(after.providers) == {"gpt"} and s.calls == 18


def test_tool_use_is_retried_once_then_chain_ends(tmp_path):
    fakes = Fakes(tools=lambda n: True)
    s = go(tmp_path, fakes)
    assert ids(s) == ["t1__claude__feedback__a1-retry__r0", "t1__claude__feedback__a1__r0"]
    assert all(r.used_tools and r.hardened is None for r in s.records) and fakes.graded == 0
    again = Fakes()
    go(tmp_path, again)
    assert again.prompts == []


def test_clean_retry_continues_the_chain(tmp_path):
    fakes = Fakes(tools=lambda n: n == 1)
    s = go(tmp_path, fakes)
    assert ids(s) == ["t1__claude__feedback__a1-retry__r0", "t1__claude__feedback__a1__r0",
                      "t1__claude__feedback__a1__r1", "t1__claude__feedback__a1__r2"]
    assert "result = 2" in fakes.prompts[2]  # the discarded reply is never fed back


def test_grader_error_is_listed_not_scored_and_regraded_without_a_call(tmp_path):
    fakes, lines = Fakes(), []

    def broken(task, steps):
        raise RuntimeError("grader failed (1)")

    s = go(tmp_path, fakes, grade=broken, log=lines.append)
    rid = "t1__claude__feedback__a1__r0"
    assert s.errors[rid].startswith("grader:") and s.records[0].hardened is None
    assert len(fakes.prompts) == 1 and any("NOT scored" in x for x in lines)
    after = Fakes(plan=lambda n: (True, True))
    s = go(tmp_path, after)
    assert after.prompts == [] and s.records[0].hardened.passed and not s.errors


def test_model_error_ends_chain_and_is_not_repeated(tmp_path):
    fakes = Fakes()
    s = go(tmp_path, fakes, ask=lambda provider, prompt, model=None: Reply("", "m", error="timeout"))
    assert list(s.errors.values()) == ["model: timeout"] and fakes.graded == 0
    again = Fakes()
    go(tmp_path, again)
    assert again.prompts == []


def test_reply_without_code_is_an_execution_failure(tmp_path):
    fakes = Fakes()
    s = go(tmp_path, fakes, rounds=1, ask=lambda provider, prompt, model=None: Reply("no idea, sorry!", "m"))
    assert s.records[0].execution.error_kind == "bad_result" and not s.errors and fakes.graded == 0


def test_export_error_is_listed_not_graded_and_stops_chain(tmp_path):
    fakes = Fakes()
    s = go(tmp_path, fakes, run_code=lambda code, bodies, out_dir, timeout_sec=60:
           ExecutionResult(ok=False, error_kind="export", error="round-trip mismatch"))
    rid = "t1__claude__feedback__a1__r0"
    assert s.errors[rid] == "export: round-trip mismatch"
    assert len(s.records) == 1 and fakes.graded == 0 and len(fakes.prompts) == 1
