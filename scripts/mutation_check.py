"""Mutation check: does some test fail when one behaviour is broken?

Copied from the review's probe, `docs/review/probes/e-baseline/mutation_check.py` (R110), which
stays where it is as evidence. It copies the working copy's files to a temporary folder outside
the repository, breaks one behaviour at a time in that copy, runs the whole test suite there and
puts the file back. Nothing in the working copy is changed (`docs/PLAN.md` 7.1 rule 4). Run it
from the repository root:

    uv run python scripts/mutation_check.py

The copy holds every file `git ls-files` lists, tracked or untracked but not ignored, as the
working copy has it, because tests read `.github/`, `scripts/` and `examples/` as well as
`src/` and `tests/`; untracked files are included so that a reviewer can drop new tests into a
checkout and run the check there. pytest runs with its own `--basetemp` in the temporary folder,
beside the copy and not inside it (rule 7), and `pyproject.toml`'s `pythonpath = ["src"]` puts
the copy's package ahead of the installed one.

Each line names one mutant: `caught` when at least one test failed with it, `SURVIVED` when every
test still passed. `[R110]` marks a mutant for a behaviour in R110's list; `[P0]` one for code
P0's tasks changed. The control must be caught, which proves the tests run against the copy. The
last line gives the counts. The exit code is 0 when the unchanged copy passes, the control is
caught and every R110 mutant is caught, and 1 otherwise. A surviving `[P0]` mutant is listed but
does not change the exit code.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
RULES, RAW = "src/submeter/attribution/rules.py", "src/submeter/store/raw.py"
SAMPLER, ROLLUP = "src/submeter/collector/sampler.py", "src/submeter/store/rollup.py"
PROVIDER, CONFIG = "src/submeter/providers/psutil_provider.py", "src/submeter/core/config.py"
QUERY, UNITS = "src/submeter/store/query.py", "src/submeter/core/units.py"
GROUP = "        group = groups.get(process.key)\n        if group is not None"
IO_DENIED = (
    "                io = io_counters()\n"
    "                read_bytes, write_bytes = int(io.read_bytes), int(io.write_bytes)\n"
    "            except psutil.AccessDenied:\n"
)
TIMEOUT_S = 900  # one run of the whole suite takes about 15 s on a Linux laptop
INHERIT = "self._inherit if rule.include_children is None else rule.include_children"
NEW_FILE = "            self.close()\n            self._file = RawFile("


@dataclass(frozen=True, slots=True)
class Mutant:
    what: str  # the behaviour that is broken
    file: str
    find: str  # text that must occur exactly once in the file
    replacement: str
    kind: str = "R110"  # "R110", "P0" or "control"


MUTANTS: tuple[Mutant, ...] = (
    Mutant(
        "control: the sampler credits no CPU at all",
        SAMPLER,
        "cpu_s = max(0.0, now.cpu_s - before.cpu_s)",
        "cpu_s = 0.0",
        "control",
    ),
    # ---- R110's behaviours ----------------------------------------------------------------
    Mutant(
        "sampler: I/O is reported as the running total, not the delta",
        SAMPLER,
        "    return max(0, now - before)",
        "    return now",
    ),
    Mutant(
        "sampler: a jump of the monotonic clock is no longer a gap",
        SAMPLER,
        "elapsed > self._gap_after_s or ",
        "",
    ),
    Mutant(
        "attribution: rule priority is ignored (file order wins)",
        RULES,
        "key=lambda pair: (-pair[1].priority, pair[0])",
        "key=lambda pair: pair[0]",
    ),
    Mutant(
        "attribution: a rule beats kernel-group membership",
        RULES,
        GROUP + ":",
        GROUP + " and not any(r.matches(process, parent) for r in self._rules):",
    ),
    Mutant(
        "attribution: inherit_from_parent ignored, inheritance always on",
        RULES,
        INHERIT,
        "True if rule.include_children is None else rule.include_children",
    ),
    Mutant(
        "attribution: inherit_from_parent ignored, inheritance always off",
        RULES,
        INHERIT,
        "False if rule.include_children is None else rule.include_children",
    ),
    Mutant(
        "attribution: Submeter's own pids are not recognised",
        RULES,
        "if process.key.pid in self._self_pids:",
        "if False:",
    ),
    Mutant(
        "attribution: a rule's cmdline condition is ignored",
        RULES,
        "if self.cmdline is not None and (",
        "if False and (",
    ),
    Mutant(
        "totals: workload memory is not summed",
        RULES,
        "self.memory_bytes = _plus(self.memory_bytes, process.memory_bytes)",
        "self.memory_bytes = process.memory_bytes",
    ),
    Mutant(
        "totals: workload totals drop all bytes read",
        RULES,
        "self.io_read_bytes = _plus(self.io_read_bytes, process.io_read_bytes)",
        "self.io_read_bytes = _plus(self.io_read_bytes, None)",
    ),
    Mutant(
        "raw: CPU pending when a process exits is thrown away",
        RAW,
        "            for key in batch.exited:",
        "            for key in ():",
    ),
    Mutant(
        "raw: CPU pending at midnight rollover is thrown away",
        RAW,
        NEW_FILE,
        "            if self._file is not None:\n"
        "                self._file.close(None)\n"
        "            self._file = RawFile(",
    ),
    Mutant(
        "raw: CPU pending at close is thrown away",
        RAW,
        "self._file.close(self._last_at)",
        "self._file.close(None)",
    ),
    Mutant(
        "raw: no keyframe after the one that opens a file",
        RAW,
        "or batch.taken_at - self._keyframe_at >= self._keyframe_interval_s",
        "or False",
    ),
    Mutant(
        "raw: a change of memory no longer writes a process row",
        RAW,
        "moved = last is None or abs(sample.memory_bytes - last) >= self._memory_step",
        "moved = last is None",
    ),
    Mutant(
        "raw: the workload of a process is never recorded",
        RAW,
        'workload_of.get(key, "unattributed")',
        '"unattributed"',
    ),
    Mutant(
        "raw: the file is not in write-ahead-log mode",
        RAW,
        "PRAGMA journal_mode=WAL",
        "PRAGMA journal_mode=DELETE",
    ),
    Mutant(
        "rollup: histograms are not time-weighted",
        ROLLUP,
        "histogram.add(self._cores, histogram.CORES, cores, interval)",
        "histogram.add(self._cores, histogram.CORES, cores, 1.0)",
    ),
    Mutant(
        "rollup: active seconds are never counted",
        ROLLUP,
        "            self._active_s += interval",
        "            self._active_s += 0.0",
    ),
    Mutant(
        "rollup: a busy sample under the active share counts as active",
        ROLLUP,
        "if cores >= self._active_share:",
        "if cores >= 0.0:",
    ),
    Mutant(
        "rollup: every bucket counts as well covered",
        ROLLUP,
        "    return bucket.covered_s >= minimum * bucket.width_s",
        "    return True",
    ),
    Mutant(
        "provider: a process whose I/O read is refused is dropped from the snapshot",
        PROVIDER,
        IO_DENIED + "                restricted = True\n",
        IO_DENIED + "                return None  # type: ignore[return-value]\n",
    ),
    Mutant(
        "provider: idle time is counted as busy time",
        PROVIDER,
        "            - t.idle\n",
        "            - 0.0\n",
    ),
    Mutant(
        "config: command-line overrides lose to environment variables",
        CONFIG,
        '        layers.append(("flag", overrides))',
        '        layers.insert(0, ("flag", overrides))',
    ),
    Mutant(
        "config: the layers are applied in reverse (the file beats the environment)",
        CONFIG,
        "    for name, layer in layers:",
        "    for name, layer in reversed(layers):",
    ),
    Mutant(
        "config: a default differs from docs/08 (idle_after 61s)",
        CONFIG,
        "idle_after: IdleAfter = 60.0",
        "idle_after: IdleAfter = 61.0",
    ),
    Mutant(
        "config: a default differs from docs/08 (retention.raw 72h)",
        CONFIG,
        "raw: RawRetention = 48 * 3600.0",
        "raw: RawRetention = 72 * 3600.0",
    ),
    Mutant(
        "config: a default differs from docs/08 (keyframe_interval 5m)",
        CONFIG,
        "keyframe_interval: KeyframeInterval = 600.0",
        "keyframe_interval: KeyframeInterval = 300.0",
    ),
    Mutant(
        "config: a range differs from docs/08 (uss_interval up to 50m)",
        CONFIG,
        'duration_range("10s", "5m")',
        'duration_range("10s", "50m")',
    ),
    Mutant(
        "config: a range is removed (backups.keep unbounded)",
        CONFIG,
        "keep: Annotated[int, AfterValidator(number_range(1, 30))] = 3",
        "keep: int = 3",
    ),
    Mutant(
        "query: the window's start on the oldest raw tick is answered hourly",
        QUERY,
        "    if start >= raw_covered_from:",
        "    if start > raw_covered_from:",
    ),
    Mutant(
        "query: raw is chosen whatever the raw files cover",
        QUERY,
        "    if start >= raw_covered_from:",
        "    if True:",
    ),
    Mutant(
        "query: a window of exactly max_points steps is merged",
        QUERY,
        "    if span / width <= max_points:",
        "    if span / width < max_points:",
    ),
    Mutant(
        "query: the merged step is rounded down, giving more than max_points",
        QUERY,
        "step = width * math.ceil(span / width / max_points)",
        "step = width * max(1, math.floor(span / width / max_points))",
    ),
    # ---- code P0's tasks changed ---------------------------------------------------------
    Mutant(
        "sampler (R57): a CPU reading after a None one is credited whole",
        SAMPLER,
        "            if now.cpu_s is not None and before.cpu_s is not None:\n"
        "                cpu_s = max(0.0, now.cpu_s - before.cpu_s)",
        "            if now.cpu_s is not None:\n"
        "                cpu_s = max(0.0, now.cpu_s - (before.cpu_s or 0.0))",
        "P0",
    ),
    Mutant(
        "sampler: a delta above interval times cores is not capped",
        SAMPLER,
        "            if cpu_s is not None and cpu_s > limit:",
        "            if cpu_s is not None and False:",
        "P0",
    ),
    Mutant(
        "sampler (I16): a missing current CPU reading is credited 0",
        SAMPLER,
        "            return None  # no reading now",
        "            return 0.0  # no reading now",
        "P0",
    ),
    Mutant(
        "totals (I7): a kernel group's workload is labelled polled",
        RULES,
        "return AccountingSource.KERNEL if workload in kernel_workloads",
        "return AccountingSource.POLLED if workload in kernel_workloads",
        "P0",
    ),
    Mutant(
        "totals (I15): a process with no CPU reading is not counted as missing",
        RULES,
        "            self.cpu_missing += 1",
        "            pass",
        "P0",
    ),
    Mutant(
        "raw (R90): CPU held for a quiet process is not written each minute",
        RAW,
        "held = pending > 0 and waited >= HELD_CPU_LIMIT_S",
        "held = False",
        "P0",
    ),
    Mutant(
        "raw (R90): CPU pending at the last tick of an hour crosses into the next",
        RAW,
        "                written += self._flush(self._last_at)",
        "                written += 0",
        "P0",
    ),
    Mutant(
        "rollup (I15): a missing I/O reading is summed as 0, not left unavailable",
        ROLLUP,
        "    if part is None:\n        return total\n",
        "    if part is None:\n        return total or 0\n",
        "P0",
    ),
    Mutant(
        "rollup (I16): a sample with no CPU reading counts as zero-core time",
        ROLLUP,
        "cores = None if sample.cpu_s is None else sample.cpu_s / interval",
        "cores = 0.0 if sample.cpu_s is None else sample.cpu_s / interval",
        "P0",
    ),
    Mutant(
        "provider (I42 b): a process with no start time is not counted",
        PROVIDER,
        "                self._unread += 1",
        "                pass",
        "P0",
    ),
    Mutant(
        "config (B7): retention.raw has no 24h floor",
        CONFIG,
        'duration_range("24h", "30d")',
        'duration_range("0s", "30d")',
        "P0",
    ),
    Mutant(
        "config (R111): an alert metric outside the seven is accepted",
        CONFIG,
        'and data["metric"] not in ALERT_METRICS:',
        "and False:",
        "P0",
    ),
    Mutant(
        "layers: core imports cli through a relative import",
        UNITS,
        "def parse_duration(value: object) -> float:",
        "def _upward() -> object:\n    from ..cli import app\n\n    return app\n\n\n"
        "def parse_duration(value: object) -> float:",
        "P0",
    ),
)


def listed_files() -> list[str]:
    """Every file git tracks, and every untracked file it does not ignore, by relative path."""
    done = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        cwd=REPO,
        capture_output=True,
        check=True,
        timeout=60,
    )
    return sorted({name for name in done.stdout.decode("utf-8").split("\0") if name})


def copy_files(copy: Path) -> int:
    """Copy each listed file that exists in the working copy; return how many were copied."""
    copied = 0
    for name in listed_files():
        source = REPO / name
        if not source.is_file():  # deleted in the working copy but still tracked
            continue
        target = copy / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        copied += 1
    return copied


def say(text: str) -> None:
    """Print one line at once, so a log written to a file shows each mutant as it ends."""
    print(text, flush=True)


def run_tests(copy: Path, basetemp: Path) -> tuple[bool, str]:
    """Run the whole suite in the copy, stopping at the first failure.

    Returns whether every test passed, and pytest's summary line, after the test that failed
    first when one did. A run that takes longer than TIMEOUT_S, as when a mutant makes a loop
    endless, counts as failed.
    """
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    command = [sys.executable, "-m", "pytest", "-q", "-x", "-rfE", "-p", "no:cacheprovider"]
    try:
        done = subprocess.run(
            [*command, f"--basetemp={basetemp}"],
            cwd=copy,
            env=env,
            capture_output=True,
            text=True,
            check=False,
            timeout=TIMEOUT_S,
        )
    except subprocess.TimeoutExpired:
        return False, f"timed out after {TIMEOUT_S} s"
    lines = done.stdout.strip().splitlines() or ["(no output)"]
    summary = lines[-1].strip("= ").split(" in ")[0]
    failed = [line.split(" - ")[0] for line in lines if line.startswith(("FAILED ", "ERROR "))]
    return done.returncode == 0, "; ".join([*failed[:1], summary])


def main() -> int:
    began = time.monotonic()
    with tempfile.TemporaryDirectory(
        prefix="submeter-mutation-", ignore_cleanup_errors=True
    ) as name:
        copy, basetemp = Path(name) / "copy", Path(name) / "basetemp"
        say(f"copied {copy_files(copy)} files")
        passed, summary = run_tests(copy, basetemp)
        say(f"unchanged copy: {summary}")
        if not passed:
            say("the unchanged copy fails its tests, so no mutant can be judged")
            return 1
        failures: list[str] = []
        counts = {"R110": [0, 0], "P0": [0, 0]}  # caught, total
        for mutant in MUTANTS:
            path = copy / mutant.file
            original = path.read_bytes()
            text = original.decode("utf-8")
            found = text.count(mutant.find)
            if found != 1:
                say(f"{mutant.file}: text found {found} times, not once: {mutant.find!r}")
                return 1
            path.write_bytes(text.replace(mutant.find, mutant.replacement).encode("utf-8"))
            try:
                survived, summary = run_tests(copy, basetemp)
            finally:
                path.write_bytes(original)
            verdict = "SURVIVED" if survived else "caught  "
            say(f"{verdict}  [{mutant.kind}] {mutant.what}  [{summary}]")
            if mutant.kind == "control":
                if survived:
                    failures.append("the control survived: the tests did not run on the copy")
                continue
            counts[mutant.kind][0] += not survived
            counts[mutant.kind][1] += 1
            if survived and mutant.kind == "R110":
                failures.append(mutant.what)
        say(f"run took {time.monotonic() - began:.0f} s")
        (r110_caught, r110_total), (p0_caught, p0_total) = counts["R110"], counts["P0"]
        say(
            f"{r110_caught} of {r110_total} R110 mutants caught, "
            f"{p0_caught} of {p0_total} P0 mutants caught (control excluded)"
        )
        return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
