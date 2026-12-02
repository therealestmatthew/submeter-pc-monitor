"""Decide which workload every process belongs to, and total the results.

Each process maps to exactly one workload, tried in this order: membership of
a tagged kernel group, then the rules in rules.toml, then inheritance from a
valid parent, then the Unattributed or Restricted bucket. Nothing is dropped,
which is what lets the parts be checked against the whole. Outside a kernel group
or a Submeter pid, a process keeps its workload for life, unless it execs into a
program a rule matches.

A parent link counts only if the parent started no later than the child,
because operating systems reuse process ids. Start stamps are the platform's
integers: on Linux they count clock ticks from boot, so a wall-clock step does
not reorder a parent and its child; on Windows they are CreateTime, wall-clock
time, where a step back between the two starts still cuts the link (CQ-11).
"""

from __future__ import annotations

import fnmatch
import re
import tomllib
from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import Final

from pydantic import model_validator

from submeter.core.models import (
    AccountingSource,
    GroupTotals,
    ProcessKey,
    ProcessSample,
    Record,
    SampleBatch,
    WorkloadSample,
)
from submeter.core.names import WorkloadName

UNATTRIBUTED: Final = "unattributed"
RESTRICTED: Final = "restricted"
SYSTEM: Final = "system"
SELF: Final = "submeter"


@lru_cache(maxsize=256)
def _pattern(text: str) -> re.Pattern[str]:
    return re.compile(text)


def _base_name(path: str) -> str:
    return re.split(r"[\\/]", path)[-1].lower()


def _folder(path: str) -> str:
    return path.replace("\\", "/").lower()


class Rule(Record):
    """One entry of rules.toml. Every condition that is given must hold."""

    workload: WorkloadName
    priority: int = 0
    exe: tuple[str, ...] = ()
    name: tuple[str, ...] = ()
    cmdline: str | None = None
    cwd: str | None = None
    parent: tuple[str, ...] = ()
    include_children: bool | None = None  # None: follow attribution.inherit_from_parent
    note: str = ""

    @model_validator(mode="after")
    def _usable(self) -> Rule:
        if not (self.exe or self.name or self.cmdline or self.cwd or self.parent):
            raise ValueError("a rule needs at least one of exe, name, cmdline, cwd or parent")
        if self.cmdline is not None:
            try:
                re.compile(self.cmdline)
            except re.error as error:
                raise ValueError(f"cmdline is not a valid pattern: {error}") from error
        return self

    def matches(self, process: ProcessSample, parent: ProcessSample | None = None) -> bool:
        """`parent` is the process that started this one, when it is known and still running."""
        exe, name = _base_name(process.exe), process.name.lower()  # both match as glob patterns
        if self.exe and not any(fnmatch.fnmatchcase(exe, p.lower()) for p in self.exe):
            return False
        if self.name and not any(fnmatch.fnmatchcase(name, p.lower()) for p in self.name):
            return False
        if self.parent and (
            parent is None or _base_name(parent.exe) not in {name.lower() for name in self.parent}
        ):
            return False
        if self.cmdline is not None and (
            process.cmdline is None or not _pattern(self.cmdline).search(" ".join(process.cmdline))
        ):
            return False
        return self.cwd is None or (
            process.cwd is not None and fnmatch.fnmatchcase(_folder(process.cwd), _folder(self.cwd))
        )


class RuleSet(Record):
    rule: tuple[Rule, ...] = ()

    @classmethod
    def load(cls, path: Path) -> RuleSet:
        with path.open("rb") as handle:
            return cls.model_validate(tomllib.load(handle))

    @property
    def needs_cwd(self) -> bool:
        """True when some rule matches on the working folder, which costs extra to read."""
        return any(rule.cwd is not None for rule in self.rule)

    def ordered(self) -> tuple[Rule, ...]:
        """Highest priority first. Order in the file breaks ties."""
        ranked = sorted(enumerate(self.rule), key=lambda pair: (-pair[1].priority, pair[0]))
        return tuple(rule for _, rule in ranked)


class Attribution(Record):
    workload: str
    reason: str
    inheritable: bool = False


class Attributor:
    def __init__(
        self,
        rules: RuleSet,
        *,
        inherit_from_parent: bool = True,
        self_pids: Collection[int] = (),
    ) -> None:
        """self_pids are every running Submeter process; each one, and its children, is Submeter."""
        self._rules = rules.ordered()
        self._inherit = inherit_from_parent
        self._self_pids = frozenset(self_pids)
        self._known: dict[ProcessKey, tuple[str, tuple[str, ...] | None, Attribution]] = {}
        self.changes: list[tuple[ProcessKey, str, str]] = []  # (process, from, to), last assign

    def set_self_pids(self, pids: Collection[int]) -> None:
        """Replace the Submeter pids from the next assign(), as holders start and stop."""
        self._self_pids = frozenset(pids)

    def assign(
        self,
        processes: Sequence[ProcessSample],
        tagged: Mapping[ProcessKey, str] | None = None,
        exited: Collection[ProcessKey] = (),
    ) -> dict[ProcessKey, Attribution]:
        """Give every process exactly one workload, with the reason it got it."""
        for key in exited:
            self._known.pop(key, None)
        self.changes = []
        groups = tagged or {}
        by_pid = {process.key.pid: process for process in processes}
        resolved: dict[ProcessKey, Attribution] = {}

        def resolve(process: ProcessSample, trail: frozenset[int]) -> Attribution:
            known = resolved.get(process.key)
            if known is not None:
                return known
            parent = by_pid.get(process.parent_pid) if process.parent_pid is not None else None
            if parent is not None and (  # both stamps are on one clock: boot ticks on Linux
                parent.key.pid == process.key.pid or parent.key.started > process.key.started
            ):
                parent = None  # a reused pid, not the process that started this one
            result = self._remembered(process, self._direct(process, groups, parent))
            if result is None and parent is not None and parent.key.pid not in trail:
                above = resolve(parent, trail | {process.key.pid})
                if above.inheritable:
                    reason = f"inherited from pid {parent.key.pid}"
                    result = Attribution(workload=above.workload, reason=reason, inheritable=True)
            if result is None:
                bucket = RESTRICTED if process.restricted else UNATTRIBUTED
                result = Attribution(workload=bucket, reason="no rule matched")
            self._known[process.key] = (process.exe, process.cmdline, result)
            resolved[process.key] = result
            return result

        for process in processes:
            resolve(process, frozenset())
        return resolved

    def _remembered(self, process: ProcessSample, direct: Attribution | None) -> Attribution | None:
        """Last batch's workload, unless a kernel group, a Submeter pid or, after exec, a rule."""
        before = self._known.get(process.key)
        if before is None:
            return direct
        exe, cmdline, kept = before
        decides = direct is not None and direct.reason in ("kernel group", "submeter itself")
        if direct is None or (not decides and (exe, cmdline) == (process.exe, process.cmdline)):
            return kept
        if direct.workload != kept.workload:
            self.changes.append((process.key, kept.workload, direct.workload))
        return direct

    def _direct(
        self,
        process: ProcessSample,
        groups: Mapping[ProcessKey, str],
        parent: ProcessSample | None,
    ) -> Attribution | None:
        group = groups.get(process.key)
        if group is not None:
            return Attribution(workload=group, reason="kernel group", inheritable=True)
        if process.key.pid in self._self_pids:
            return Attribution(workload=SELF, reason="submeter itself", inheritable=True)
        for rule in self._rules:
            if rule.matches(process, parent):
                return Attribution(
                    workload=rule.workload,
                    reason=f"rule for {rule.workload}",
                    inheritable=(
                        self._inherit if rule.include_children is None else rule.include_children
                    ),
                )
        return None


def _plus(total: int | None, reading: int | None) -> int | None:
    """A sum over the readings given so far: None until one is given, never None taken as 0."""
    if reading is None:
        return total
    return reading if total is None else total + reading


@dataclass(slots=True)
class _Total:
    """One workload's sums over its polled processes, each kept apart from its missing count."""

    cpu_s: float | None = None
    cpu_missing: int = 0
    memory_bytes: int | None = None
    io_read_bytes: int | None = None
    io_write_bytes: int | None = None
    io_missing: int = 0
    total_unit_bytes: int | None = None
    total_unit_read_at: list[float | None] = field(default_factory=list)
    gpu_busy_s: dict[str, float] | None = None
    gpu_missing: int = 0
    processes: int = 0
    started: int = 0

    def add(self, process: ProcessSample) -> None:
        if process.cpu_s is None:
            self.cpu_missing += 1
        else:
            self.cpu_s = process.cpu_s if self.cpu_s is None else self.cpu_s + process.cpu_s
        self.memory_bytes = _plus(self.memory_bytes, process.memory_bytes)
        self.io_read_bytes = _plus(self.io_read_bytes, process.io_read_bytes)
        self.io_write_bytes = _plus(self.io_write_bytes, process.io_write_bytes)
        self.io_missing += process.io_read_bytes is None or process.io_write_bytes is None
        if process.memory_total_unit_bytes is not None:
            self.total_unit_bytes = _plus(self.total_unit_bytes, process.memory_total_unit_bytes)
            self.total_unit_read_at.append(process.memory_total_unit_read_at)
        if process.gpu_engine_busy_s is None:
            self.gpu_missing += 1
        else:
            if self.gpu_busy_s is None:
                self.gpu_busy_s = {}
            engines = self.gpu_busy_s
            for engine, busy_s in process.gpu_engine_busy_s:
                engines[engine] = engines.get(engine, 0.0) + busy_s
        self.processes += 1
        self.started += process.first_seen

    def use_group(self, group: GroupTotals) -> None:
        """Take the kernel group's CPU, I/O and process count, which include the processes
        polling missed. I/O the group cannot report is unavailable, not the polled sum (R61).
        Memory stays the sum over the members polling saw; the members it did not see are
        counted as missing the total unit (I26)."""
        seen = self.processes
        self.cpu_s, self.cpu_missing, self.processes = group.cpu_s, 0, group.processes
        self.io_read_bytes, self.io_write_bytes = group.io_read_bytes, group.io_write_bytes
        unread = group.io_read_bytes is None or group.io_write_bytes is None
        self.io_missing = group.processes if unread else 0
        self.gpu_missing += max(0, group.processes - seen)

    def sample(self, batch: SampleBatch, workload: str, source: AccountingSource) -> WorkloadSample:
        read = len(self.total_unit_read_at)
        stamps = [stamp for stamp in self.total_unit_read_at if stamp is not None]
        age = batch.taken_at - min(stamps) if stamps and len(stamps) == read else None
        gpu = None if self.gpu_busy_s is None else tuple(sorted(self.gpu_busy_s.items()))
        return WorkloadSample(
            taken_at=batch.taken_at,
            interval_s=batch.interval_s,
            workload=workload,
            source=source,
            cpu_s=self.cpu_s,
            memory_bytes=self.memory_bytes,
            io_read_bytes=self.io_read_bytes,
            io_write_bytes=self.io_write_bytes,
            processes=self.processes,
            started=self.started,
            memory_total_unit_bytes=self.total_unit_bytes,
            memory_total_unit_age_s=age,
            gpu_engine_busy_s=gpu,
            io_missing=self.io_missing,
            memory_missing=max(0, self.processes - read),
            gpu_missing=self.gpu_missing,
            cpu_missing=self.cpu_missing,
        )


def aggregate(
    batch: SampleBatch,
    assignment: Mapping[ProcessKey, Attribution],
    *,
    kernel_workloads: Mapping[str, GroupTotals] = {},
) -> tuple[WorkloadSample, ...]:
    """Total a batch per workload, largest CPU user first, and those with no CPU figure last.

    Each figure follows I15: the sum over the processes that gave a reading, with the count of
    those that did not; None when none did, never 0. A tagged workload reports its kernel
    group's CPU, I/O and process count in place of its polled sum, because the group's figures
    include the processes that polling missed. source names the path that measured the CPU
    time (I7 (a)): kernel for a tagged group, polled otherwise, Restricted included (R65).
    """
    totals: dict[str, _Total] = {}
    for process in batch.processes:
        totals.setdefault(assignment[process.key].workload, _Total()).add(process)
    for workload, group in kernel_workloads.items():
        totals.setdefault(workload, _Total()).use_group(group)

    def source(workload: str) -> AccountingSource:
        return AccountingSource.KERNEL if workload in kernel_workloads else AccountingSource.POLLED

    samples = (
        total.sample(batch, workload, source(workload)) for workload, total in totals.items()
    )
    return tuple(sorted(samples, key=_cpu_order))


def _cpu_order(sample: WorkloadSample) -> tuple[bool, float]:
    """Largest CPU first; a workload with no CPU figure after every one with a figure (CQ-24).
    The sort is stable, so workloads that compare equal keep their order."""
    if sample.cpu_s is None:
        return True, 0.0
    return False, -sample.cpu_s
