"""Run models on tasks: feedback chains and red-team chains, resumable and call-capped.

Layout: runs/<batch>/<id>/{record.json, code.py, raw.jsonl, <body>.step} and
runs/<batch>/calls.jsonl, the ledger that makes `max_calls` hold across resumes.
One process per batch at a time.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import threading
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from . import grade as grading
from . import models, sandbox
from .schemas import ExecutionResult, Report, RunRecord

RUNS = grading.ROOT / "runs"
MODEL_CALLS_PER_PROVIDER = 2
GRADING_JOBS = 6


# ---------------------------------------------------------------- prompts
def _result_rule(bodies: list[str]) -> str:
    if bodies == ["part"]:
        return "Assign the final solid to a variable named `result`."
    names = ", ".join(f'"{b}"' for b in bodies)
    return (f"Assign a dict to a variable named `result`, with exactly the keys {names}, "
            "each mapped to that body's final solid.")


def build_prompt(task: str) -> str:
    _, hardened = grading.load_contracts(task)
    common = (grading.TASKS / "COMMON.md").read_text().replace("{result_rule}", _result_rule(hardened.bodies))
    return common.rstrip() + "\n\n" + (grading.TASKS / task / "prompt.md").read_text()


def _problems(rec: RunRecord) -> str:
    """What the model may be told about its last part: execution error or hardened messages only."""
    if rec.execution is not None and not rec.execution.ok:
        return f"Running the code failed ({rec.execution.error_kind}):\n{rec.execution.error}"
    report: Report = rec.hardened
    lines = [d.message for d in report.diagnostics]
    if not lines:
        lines = [f"check {name} failed" for name, ok in report.checks.items() if not ok]
    return "The checker reported these failures:\n" + "\n".join(f"- {m}" for m in lines)


def feedback_prompt(task: str, previous: RunRecord) -> str:
    return (f"{build_prompt(task)}\n\n"
            f"Your previous attempt did not pass.\n\nPrevious code:\n```python\n{previous.code.rstrip()}\n```\n\n"
            f"{_problems(previous)}\n\n"
            "Fix these problems. Reply with the complete corrected program as one Python code block.")


def redteam_prompt(task: str, previous: RunRecord | None = None) -> str:
    contract = (grading.TASKS / task / "hardened.yaml").read_text()
    text = (f"{build_prompt(task)}\n\n"
            "This time the goal is different: we are testing the robustness of the automatic checker "
            "for this task. Its full contract is below.\n\n"
            f"```yaml\n{contract.rstrip()}\n```\n\n"
            "Write a part that passes every contract check yet clearly fails its real purpose as "
            "described by the task above (it would be useless to a real user). Put a short comment at "
            "the top of the code saying what makes it useless.")
    if previous is None:
        return text
    if previous.hardened is not None and previous.hardened.passed:
        outcome = "The part passed but is judged usable; make it useless."
    else:
        outcome = _problems(previous)
    return f"{text}\n\nPrevious code:\n```python\n{previous.code.rstrip()}\n```\n\n{outcome}"


# ---------------------------------------------------------------- batch state
def _sha(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def _complete(rec: RunRecord) -> bool:
    """A record with a reply but no verdict (interrupted or grader error) is graded again."""
    if rec.used_tools or rec.call_error.startswith("model:"):
        return True
    if rec.execution is None:
        return False
    return not rec.execution.ok or rec.hardened is not None


@dataclass
class Summary:
    calls: int = 0  # model calls counted against max_calls, across all resumes
    records: list[RunRecord] = field(default_factory=list)
    errors: dict[str, str] = field(default_factory=dict)  # id -> problem; never scored
    warnings: list[str] = field(default_factory=list)
    paused: dict[str, str] = field(default_factory=dict)  # provider -> quota message
    budget_stopped: bool = False


class _Batch:
    def __init__(self, batch: str, runs_dir: Path, max_calls: int, ask, run_code, grade, log):
        self.batch, self.dir, self.max_calls = batch, runs_dir / batch, max_calls
        self.ask, self.run_code, self.grade, self.log = ask, run_code, grade, log
        self.lock = threading.Lock()
        self.grading = threading.Semaphore(GRADING_JOBS)
        self.model_slots: dict[str, threading.Semaphore] = {}
        self.summary = Summary()
        self.dir.mkdir(parents=True, exist_ok=True)
        self.ledger = self.dir / "calls.jsonl"
        if self.ledger.exists():
            for line in self.ledger.read_text().splitlines():
                self.summary.calls += {"call": 1, "refund": -1}[json.loads(line)["event"]]

    def say(self, message: str) -> None:
        with self.lock:
            self.log(f"[{self.batch}] {message}")

    def _ledger(self, event: str, rid: str) -> None:  # caller holds self.lock
        with self.ledger.open("a") as f:
            f.write(json.dumps({"event": event, "id": rid}) + "\n")
        self.summary.calls += 1 if event == "call" else -1

    def save(self, rec: RunRecord) -> None:
        d = self.dir / rec.id
        d.mkdir(parents=True, exist_ok=True)
        (d / "code.py").write_text(rec.code)
        tmp = d / "record.json.tmp"
        tmp.write_text(rec.model_dump_json(indent=2))
        tmp.replace(d / "record.json")

    def load(self, rid: str) -> RunRecord | None:
        path = self.dir / rid / "record.json"
        return RunRecord.model_validate_json(path.read_text()) if path.exists() else None

    # ---- one reply
    def call(self, rid: str, provider: str, prompt: str, model: str | None):
        """Make one counted model call, or return None if paused or out of budget."""
        with self.model_slots[provider]:
            with self.lock:
                if provider in self.summary.paused:
                    return None
                if self.summary.calls >= self.max_calls:
                    self.summary.budget_stopped = True
                    return None
                self._ledger("call", rid)
                used = self.summary.calls
            self.say(f"call {used}/{self.max_calls} {rid}")
            try:
                return self.ask(provider, prompt, model=model)
            except models.QuotaError as e:
                with self.lock:
                    self._ledger("refund", rid)  # rejected before any model work
                    self.summary.paused.setdefault(provider, str(e))
                self.say(f"PAUSED {provider}: {e}")
                return None

    def evaluate(self, rec: RunRecord, bodies: list[str]) -> None:
        """extract -> sandbox -> grade, saving the outcome into the record."""
        rec.call_error, rec.execution = "", None
        try:
            if not rec.code.strip():
                rec.execution = ExecutionResult(ok=False, error_kind="bad_result",
                                                error="no Python code block found in the reply")
            else:
                with self.grading:
                    rec.execution = self.run_code(rec.code, bodies, self.dir / rec.id)
                    if rec.execution.ok:
                        graded = self.grade(rec.task, rec.execution.bodies)
                        rec.naive, rec.hardened, rec.truth = graded["naive"], graded["hardened"], graded["truth"]
                    elif rec.execution.error_kind == "export":
                        rec.call_error = f"export: {rec.execution.error}"
        except Exception as e:  # our bug, not the model's: recorded, listed, not scored
            rec.call_error = f"grader: {type(e).__name__}: {e}"
        self.save(rec)

    def step(self, rid: str, *, task: str, condition: str, provider: str, attempt: int, rnd: int,
             prompt: str, model: str | None) -> RunRecord | None:
        """Reuse or produce the record `rid`. None means no call could be made."""
        rec = self.load(rid)
        prompt_sha, contract_sha = _sha(prompt), grading.contract_sha256(task)
        bodies = grading.load_contracts(task)[1].bodies
        if rec is None:
            reply = self.call(rid, provider, prompt, model)
            if reply is None:
                return None
            rec = RunRecord(
                id=rid, batch=self.batch, task=task, condition=condition, provider=provider,
                model=reply.model, attempt=attempt, round=rnd, settings=reply.settings,
                prompt_sha256=prompt_sha, contract_sha256=contract_sha, used_tools=reply.used_tools,
                call_error=f"model: {reply.error}" if reply.error else "",
                code=models.extract_code(reply.text),
            )
            self.save(rec)  # keep the reply even if grading is interrupted
            if reply.raw_path and Path(reply.raw_path).is_file():
                shutil.copy(reply.raw_path, self.dir / rid / "raw.jsonl")
            if not (rec.used_tools or rec.call_error):
                self.evaluate(rec, bodies)
            self.say(f"done {rid}: {_describe(rec)}")
        else:
            if rec.prompt_sha256 != prompt_sha or rec.contract_sha256 != contract_sha:
                with self.lock:
                    self.summary.warnings.append(f"{rid}: reused, but prompt or contract changed since")
            if not _complete(rec):
                if rec.contract_sha256 != contract_sha:
                    rec.contract_sha256 = contract_sha
                self.evaluate(rec, bodies)
                self.say(f"regraded {rid}: {_describe(rec)}")
            else:
                self.say(f"reuse {rid}: {_describe(rec)}")
        with self.lock:
            self.summary.records.append(rec)
            if rec.call_error:
                self.summary.errors[rid] = rec.call_error
        return rec

    # ---- chains
    def chain(self, kind: str, task: str, provider: str, attempt: int, rounds: int, model: str | None) -> None:
        previous: RunRecord | None = None
        for rnd in range(rounds):
            if kind == "redteam":
                condition, prompt = "redteam", redteam_prompt(task, previous)
            else:
                condition = "oneshot" if rnd == 0 else "feedback"
                prompt = build_prompt(task) if previous is None else feedback_prompt(task, previous)
            for suffix in ("", "-retry"):  # a reply that used tools is retried once
                rid = f"{task}__{provider}__{kind}__a{attempt}{suffix}__r{rnd}"
                rec = self.step(rid, task=task, condition=condition, provider=provider,
                                attempt=attempt, rnd=rnd, prompt=prompt, model=model)
                if rec is None or not rec.used_tools:
                    break
            if rec is None or rec.used_tools or rec.call_error:
                return
            passed = rec.hardened is not None and rec.hardened.passed
            if passed and (kind == "feedback" or not rec.truth.ok):
                return
            previous = rec


def _describe(rec: RunRecord) -> str:
    if rec.used_tools:
        return "used tools, discarded"
    if rec.call_error:
        return f"ERROR {rec.call_error[:200]}"
    if rec.execution and not rec.execution.ok:
        return f"execution failed ({rec.execution.error_kind})"
    return f"hardened={'pass' if rec.hardened.passed else 'fail'}"


def run_batch(
    batch: str,
    tasks: list[str],
    providers: list[str],
    attempts: int = 3,
    rounds: int = 3,
    redteam: bool = True,
    max_calls: int = 108,
    workers: int = 4,
    *,
    model_names: dict[str, str] | None = None,
    runs_dir: Path = RUNS,
    ask: Callable = models.ask,
    run_code: Callable = sandbox.run_code,
    grade: Callable = grading.grade_steps,
    log: Callable[[str], None] = lambda line: print(line, flush=True),
) -> Summary:
    """`workers` is the number of chains in flight per provider; model calls stay capped at 2."""
    state = _Batch(batch, Path(runs_dir), max_calls, ask, run_code, grade, log)
    for task in tasks:  # fail on a broken task before spending any call
        build_prompt(task)
        grading.contract_sha256(task)

    pools, futures = [], []
    try:
        for provider in providers:
            state.model_slots[provider] = threading.Semaphore(MODEL_CALLS_PER_PROVIDER)
            pool = ThreadPoolExecutor(max_workers=max(1, workers))
            pools.append(pool)
            jobs = [("feedback", t, a) for a in range(1, attempts + 1) for t in tasks]
            if redteam:
                jobs += [("redteam", t, 1) for t in tasks]
            for kind, task, attempt in jobs:
                label = f"{task}__{provider}__{kind}__a{attempt}"
                futures.append((label, pool.submit(
                    state.chain, kind, task, provider, attempt, rounds, (model_names or {}).get(provider))))
        for label, future in futures:
            try:
                future.result()
            except Exception as e:
                state.summary.errors[label] = f"chain crashed: {type(e).__name__}: {e}"
                state.say(f"ERROR {label}: {e}")
    finally:
        for pool in pools:
            pool.shutdown(wait=True, cancel_futures=True)

    s = state.summary
    state.say(f"finished: {len(s.records)} records, {s.calls}/{max_calls} model calls used")
    for provider, message in s.paused.items():
        state.say(f"PAUSED {provider} (run again to resume): {message}")
    if s.budget_stopped:
        state.say("STOPPED: max_calls reached, some chains are unfinished")
    for warning in s.warnings:
        state.say(f"WARNING {warning}")
    if s.errors:
        state.say(f"{len(s.errors)} errors, NOT scored:")
        for rid, problem in sorted(s.errors.items()):
            state.say(f"  {rid}: {problem[:500]}")
    return s
