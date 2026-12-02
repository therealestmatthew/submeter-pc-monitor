"""Tests for attribution: which workload each process belongs to, and the totals."""

from __future__ import annotations

import sys
from pathlib import Path
from types import SimpleNamespace

import psutil
import pytest
from builders import (
    DAY0,
    HOUR,
    MB,
    batch,
    cpu_total,
    fake_process,
    names,
    proc,
    sample,
    snap,
    workload_cpu_total,
)

from submeter.attribution.rules import (
    RESTRICTED,
    SELF,
    UNATTRIBUTED,
    Attributor,
    Rule,
    RuleSet,
    aggregate,
)
from submeter.collector.sampler import Sampler
from submeter.core.models import GroupTotals, ProcessKey, SampleBatch
from submeter.providers import psutil_provider


def test_attribution_order_inheritance_and_conservation() -> None:
    rules = RuleSet(
        rule=(
            Rule(workload="tools", exe=("tool",), priority=1),
            Rule(workload="browser", exe=("chrome.exe",), priority=5, include_children=True),
        )
    )
    sampler = Sampler()
    before = [
        proc(10, 0, exe=r"C:\Apps\chrome.exe"),
        proc(11, 0, parent=10, started=101, exe="helper"),
        proc(12, 0, parent=10, started=99, exe="older"),
        proc(13, 0, exe="mystery", restricted=True, cmdline=None),
        proc(14, 0),
        proc(15, 0, exe="agent"),
    ]
    sampler.ingest(snap(1000, before))
    after = [p.model_copy(update={"cpu_s": 0.1 * (i + 1)}) for i, p in enumerate(before)]
    batch = sampler.ingest(snap(1001, after))
    assert batch is not None
    tagged = {ProcessKey(pid=15, started=100): "agent:refactor"}
    assignment = Attributor(rules, inherit_from_parent=False).assign(batch.processes, tagged)
    names = {key.pid: value.workload for key, value in assignment.items()}
    assert names == {
        10: "browser",
        11: "browser",
        12: UNATTRIBUTED,
        13: RESTRICTED,
        14: "tools",
        15: "agent:refactor",
    }
    group = GroupTotals(cpu_s=0.9, io_read_bytes=None, io_write_bytes=None, processes=1)
    totals = aggregate(batch, assignment, kernel_workloads={"agent:refactor": group})
    polled = [total for total in totals if total.workload != "agent:refactor"]
    assert workload_cpu_total(polled) == pytest.approx(
        cpu_total(sample for sample in batch.processes if sample.key.pid != 15)
    )
    tagged_total = next(total for total in totals if total.workload == "agent:refactor")
    assert (tagged_total.cpu_s, tagged_total.source.value) == (0.9, "kernel")  # polled sum 0.6


def test_rules_file_loads_and_rejects_empty_rules(tmp_path: Path) -> None:
    file = tmp_path / "rules.toml"
    file.write_text(
        '[[rule]]\nworkload = "ide"\npriority = 50\nexe = ["Code.exe"]\n'
        "[[rule]]\nworkload = \"builds\"\ncwd = 'C:\\src\\**'\n"
    )
    assert [rule.workload for rule in RuleSet.load(file).ordered()] == ["ide", "builds"]
    assert (
        RuleSet.load(file).needs_cwd
        and not RuleSet(rule=(Rule(workload="a", exe=("a",)),)).needs_cwd
    )
    with pytest.raises(ValueError, match="at least one of"):
        Rule(workload="nothing")


def test_a_rule_can_match_on_the_parent_program() -> None:
    rules = RuleSet(rule=(Rule(workload="from-shell", parent=("Explorer.EXE",)),))
    started = [
        proc(20, 0, exe=r"C:\Windows\explorer.exe"),
        proc(21, 0, parent=20, started=101, exe="notepad.exe"),
        proc(22, 0, parent=20, started=99, exe="older.exe"),  # pid 20 was reused: not its parent
        proc(23, 0, exe="orphan.exe"),
    ]
    sampler = Sampler()
    sampler.ingest(snap(1000, started))
    batch = sampler.ingest(snap(1001, started))
    assert batch is not None
    assignment = Attributor(rules, inherit_from_parent=False).assign(batch.processes)
    assert {key.pid: value.workload for key, value in assignment.items()} == {
        20: UNATTRIBUTED,
        21: "from-shell",
        22: UNATTRIBUTED,
        23: UNATTRIBUTED,
    }


@pytest.mark.skipif(
    sys.platform != "linux", reason="Linux only: on Windows CreateTime is wall-clock time (CQ-11)"
)
def test_a_wall_clock_step_does_not_cut_a_child_from_its_parent(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """R56: the build starts at 09:00 by the wall clock, the clock is stepped back an hour, and
    its compiler starts 5 s later by the boot clock, at 08:00:05 by the wall clock."""
    build = fake_process(10, exe="/usr/bin/make", name="make", create_time=DAY0 + 9 * HOUR)
    compiler = fake_process(
        11, exe="/usr/bin/cc", name="cc", create_time=DAY0 + 8 * HOUR + 5, ppid=10
    )
    ticks = {10: 360_000, 11: 360_500}  # clock ticks since boot, 100 to the second
    monkeypatch.setattr(psutil_provider, "start_stamp", ticks.__getitem__, raising=False)
    boot_clock = iter([(3_600.0, 3_600.0), (3_605.0, 3_605.0)])  # (boot clock, awake clock)
    monkeypatch.setattr(psutil_provider, "_clocks", lambda: next(boot_clock))
    wall = iter([DAY0 + 9 * HOUR + 1, DAY0 + 8 * HOUR + 6])
    monkeypatch.setattr(psutil_provider, "time", SimpleNamespace(time=lambda: next(wall)))
    listed = [build]
    monkeypatch.setattr(psutil, "process_iter", lambda: iter(listed))
    provider, sampler = psutil_provider.PsutilProvider(), Sampler()
    sampler.ingest(provider.snapshot())
    listed.append(compiler)
    batch = sampler.ingest(provider.snapshot())
    assert batch is not None and not batch.gap
    rules = RuleSet(rule=(Rule(workload="builds", exe=("make",), include_children=True),))
    assert names(Attributor(rules).assign(batch.processes)) == {10: "builds", 11: "builds"}


def test_include_children_overrides_the_global_setting_both_ways() -> None:
    rules = RuleSet(
        rule=(
            Rule(workload="builds", exe=("make",), include_children=False),
            Rule(workload="browser", exe=("chrome",), include_children=True),
            Rule(workload="ide", exe=("code",)),  # omitted: follows inherit_from_parent
        )
    )
    processes = [sample(10, "make"), sample(11, "cc", 10), sample(20, "chrome")]
    processes += [sample(21, "gpu", 20), sample(30, "code"), sample(31, "node", 30)]
    on = names(Attributor(rules, inherit_from_parent=True).assign(processes))
    off = names(Attributor(rules, inherit_from_parent=False).assign(processes))
    assert (on[11], on[21], on[31]) == (UNATTRIBUTED, "browser", "ide")
    assert (off[11], off[21], off[31]) == (UNATTRIBUTED, "browser", UNATTRIBUTED)


def test_every_submeter_pid_and_its_children_are_submeter() -> None:
    processes = [sample(10, "python"), sample(20, "python"), sample(21, "sh", 20)]
    assignment = Attributor(RuleSet(), self_pids={10, 20}).assign([*processes, sample(30, "x")])
    assert names(assignment) == {10: SELF, 20: SELF, 21: SELF, 30: UNATTRIBUTED}


def test_a_pid_registered_after_its_first_batch_moves_to_submeter() -> None:
    attributor = Attributor(RuleSet(rule=(Rule(workload="agent", exe=("bash",)),)), self_pids=[10])
    holder = sample(20, "python", 5)  # started by an agent's shell before its pid is known
    assert names(attributor.assign([sample(5, "bash"), holder]))[20] == "agent"
    attributor.set_self_pids({10, 20})
    assert names(attributor.assign([sample(5, "bash"), holder]))[20] == SELF
    assert attributor.changes == [(holder.key, "agent", SELF)]


def test_an_inherited_workload_lasts_for_the_life_of_the_process() -> None:
    rules = RuleSet(
        rule=(
            Rule(workload="agent", exe=("bash",)),
            Rule(workload="services", parent=("systemd",)),
            Rule(workload="db", exe=("postgres",)),
        )
    )
    attributor = Attributor(rules)
    kids = [sample(21, "node", 20), sample(22, "vite", 20), sample(23, "sh", 20)]
    first = names(attributor.assign([sample(1, "systemd"), sample(20, "bash"), *kids]))
    # The shell exits: 21 keeps a stale parent pid, 22 is re-parented to systemd, 23 execs.
    later = [sample(1, "systemd"), kids[0], sample(22, "vite", 1), sample(23, "postgres", 20)]
    second = names(attributor.assign(later))
    assert [first[pid] for pid in (21, 22, 23)] == ["agent"] * 3
    assert [second[pid] for pid in (21, 22, 23)] == ["agent", "agent", "db"]
    assert attributor.changes == [(ProcessKey(pid=23, started=123), "agent", "db")]
    gone = names(attributor.assign(later[:3], exited=[kids[1].key]))  # forgotten once exited
    assert (gone[21], gone[22]) == ("agent", "services")
    attributor.assign(later[:3], {kids[0].key: "agent:run"})  # 21 joins a kernel group late
    assert attributor.changes == [(kids[0].key, "agent", "agent:run")]


def test_capacity_reconciles_with_a_not_seen_by_polling_term() -> None:
    processes = [sample(20, "bash", cpu_s=0.2), sample(30, "agent", cpu_s=0.3), sample(40, "x")]
    batch = SampleBatch.model_validate(
        {"taken_at": 1001.0, "interval_s": 1.0, "gap": False, "processes": processes}
        | {"exited": (), "logical_cores": 4, "cpu_busy_s": 1.5, "memory_available_bytes": MB}
    )
    rules = RuleSet(rule=(Rule(workload="agent", exe=("bash",)),))
    assignment = Attributor(rules).assign(processes, {processes[1].key: "agent:run"})
    group = GroupTotals(cpu_s=0.6, io_read_bytes=None, io_write_bytes=None, processes=2)
    totals = aggregate(batch, assignment, kernel_workloads={"agent:run": group})
    capacity = batch.interval_s * batch.logical_cores
    workloads = workload_cpu_total(totals)  # the group's 0.6, not the polled 0.3
    idle, system = capacity - batch.cpu_busy_s, 0.0  # nothing is assigned to System yet
    not_seen = batch.cpu_busy_s - workloads - system
    assert min(capacity, idle, workloads, system, not_seen) >= 0
    assert idle + workloads + system + not_seen == pytest.approx(capacity)
    assert not_seen == pytest.approx(0.7)


def test_a_group_polling_never_saw_reports_its_io_and_memory_unavailable() -> None:
    batch = SampleBatch.model_validate(
        {"taken_at": 1001.0, "interval_s": 1.0, "gap": False, "processes": ()}
        | {"exited": (), "logical_cores": 4, "cpu_busy_s": 1.0, "memory_available_bytes": MB}
    )
    group = GroupTotals(cpu_s=0.6, io_read_bytes=None, io_write_bytes=None, processes=2)
    (total,) = aggregate(batch, {}, kernel_workloads={"agent:run": group})
    assert total.cpu_s == pytest.approx(0.6)
    fields: tuple[object, ...] = (total.io_read_bytes, total.io_write_bytes, total.memory_bytes)
    assert fields == (None, None, None)


def test_a_workload_whose_members_lack_uss_is_partial_with_the_count() -> None:
    """R46 and I15: the total unit sums the members with a reading and counts the others."""
    read = sample(20, "chrome", memory_total_unit_bytes=300 * MB, memory_total_unit_read_at=995.0)
    members = [read, sample(21, "chrome")]  # 21 has no total-unit reading this tick
    rules = RuleSet(rule=(Rule(workload="browser", exe=("chrome",)),))
    assignment = Attributor(rules).assign(members)
    (partial,) = aggregate(batch(1001.0, 1.0, processes=tuple(members)), assignment)
    assert (partial.memory_total_unit_bytes, partial.memory_missing) == (300 * MB, 1)
    assert partial.memory_total_unit_age_s == pytest.approx(6.0)  # the oldest reading's age
    assert partial.memory_bytes == 2 * MB  # the growth unit stays a field of its own
    (full,) = aggregate(batch(1001.0, 1.0, processes=(read,)), assignment)
    assert (full.memory_total_unit_bytes, full.memory_missing) == (300 * MB, 0)


def test_gpu_load_sums_per_engine_type() -> None:
    """GPU busy seconds add per engine type; a workload with no reading reads None, not 0."""
    members = [
        sample(30, "game", gpu_engine_busy_s=(("3D", 0.5), ("Copy", 0.25))),
        sample(31, "game", gpu_engine_busy_s=(("3D", 0.25), ("VideoDecode", 0.125))),
        sample(32, "game"),
        sample(40, "tool"),
    ]
    rules = RuleSet(rule=(Rule(workload="game", exe=("game",)),))
    totals = aggregate(
        batch(1001.0, 1.0, processes=tuple(members)), Attributor(rules).assign(members)
    )
    by_name = {total.workload: total for total in totals}
    assert by_name["game"].gpu_engine_busy_s == (
        ("3D", 0.75),
        ("Copy", 0.25),
        ("VideoDecode", 0.125),
    )
    assert by_name["game"].gpu_missing == 1
    assert (by_name[UNATTRIBUTED].gpu_engine_busy_s, by_name[UNATTRIBUTED].gpu_missing) == (None, 1)


def test_priority_decides_between_rules_and_a_kernel_group_beats_every_rule() -> None:
    """R110, rule priority and kernel-group precedence. Mutants caught: priority ignored, so
    file order wins; a rule that matches beating the process's kernel-group membership.

    Of two rules that both match, the higher priority wins wherever it sits in the file, and
    file order breaks a tie. A process in a tagged kernel group takes the group's workload even
    when the highest rule matches it.
    """
    rules = RuleSet(
        rule=(
            Rule(workload="first-low", exe=("tool",), priority=1),
            Rule(workload="tie-first", exe=("cc",), priority=5),
            Rule(workload="tie-second", exe=("cc",), priority=5),
            Rule(workload="last-high", exe=("tool",), priority=9),
        )
    )
    assert [rule.workload for rule in rules.ordered()] == [
        "last-high",
        "tie-first",
        "tie-second",
        "first-low",
    ]
    processes = [sample(10, "tool"), sample(11, "cc"), sample(12, "tool")]
    assignment = Attributor(rules).assign(processes, {processes[2].key: "agent:run"})
    assert names(assignment) == {10: "last-high", 11: "tie-first", 12: "agent:run"}
    assert assignment[processes[2].key].reason == "kernel group"


def test_a_rule_with_a_cmdline_pattern_matches_only_that_command_line() -> None:
    """R110, the cmdline condition. Mutant caught: a rule's cmdline condition ignored.

    The pattern is searched in the arguments joined by spaces. A process whose command line
    does not match, or was not read, does not match the rule.
    """
    rule = Rule(workload="django", exe=("python*",), cmdline=r"manage\.py runserver")
    rules = RuleSet(rule=(rule,))
    processes = [
        sample(10, "python3", cmdline=("python3", "manage.py", "runserver", "8000")),
        sample(11, "python3", cmdline=("python3", "manage.py", "migrate")),
        sample(12, "python3", cmdline=None),
    ]
    assert names(Attributor(rules).assign(processes)) == {
        10: "django",
        11: UNATTRIBUTED,
        12: UNATTRIBUTED,
    }
    assert [rule.matches(process) for process in processes] == [True, False, False]


def test_a_workload_total_sums_memory_io_and_cpu_over_its_processes() -> None:
    """R110, aggregate sums. Mutants caught: workload memory not summed (the last process's
    figure kept); the bytes read dropped from the workload total."""
    members = [
        sample(10, "game", cpu_s=0.25, memory_bytes=3 * MB, io_read_bytes=700, io_write_bytes=70),
        sample(11, "game", cpu_s=0.5, memory_bytes=5 * MB, io_read_bytes=300, io_write_bytes=30),
        sample(12, "game", cpu_s=0.125, memory_bytes=MB, io_read_bytes=0, io_write_bytes=0),
    ]
    rules = RuleSet(rule=(Rule(workload="game", exe=("game",)),))
    (total,) = aggregate(
        batch(1001.0, 1.0, processes=tuple(members)), Attributor(rules).assign(members)
    )
    assert total.workload == "game" and total.processes == 3
    assert total.cpu_s == pytest.approx(0.875)
    assert total.memory_bytes == 9 * MB
    assert (total.io_read_bytes, total.io_write_bytes, total.io_missing) == (1000, 100, 0)


def test_a_workload_none_of_whose_members_has_cpu_reads_none() -> None:
    """I15 and I16: no member with a CPU reading makes the workload's CPU None, never 0, with
    every member counted as missing; it sorts after every workload with a figure (CQ-24). A
    tagged workload still reports its kernel group's CPU."""
    members = [
        sample(30, "game", cpu_s=None),
        sample(31, "game", cpu_s=None),
        sample(40, "tool", cpu_s=0.0),
    ]
    rules = RuleSet(rule=(Rule(workload="game", exe=("game",)),))
    assignment = Attributor(rules).assign(members)
    polled = batch(1001.0, 1.0, processes=tuple(members))
    totals = aggregate(polled, assignment)
    assert [total.workload for total in totals] == [UNATTRIBUTED, "game"]
    unattributed, game = totals
    assert (game.cpu_s, game.cpu_missing, game.processes) == (None, 2, 2)
    assert (unattributed.cpu_s, unattributed.cpu_missing) == (0.0, 0)
    group = GroupTotals(cpu_s=0.6, io_read_bytes=None, io_write_bytes=None, processes=2)
    tagged = aggregate(polled, assignment, kernel_workloads={"game": group})
    by_name = {total.workload: total for total in tagged}
    kernel = by_name["game"]
    assert (kernel.cpu_s, kernel.cpu_missing, kernel.source.value) == (0.6, 0, "kernel")


def test_restricted_is_polled_with_partial_marks_and_memory_unavailable() -> None:
    """R65 and I7 (a): the source names the CPU path; each figure carries its own mark."""
    readings = [(0.25, None, None), (None, None, None), (0.5, 4096, 512)]  # CPU, read, written
    members = [
        sample(
            50 + i, "x", restricted=True, cmdline=None, cpu_s=cpu, io_read_bytes=r, io_write_bytes=w
        )
        for i, (cpu, r, w) in enumerate(readings)
    ]
    assignment = Attributor(RuleSet()).assign(members)
    (total,) = aggregate(batch(1001.0, 1.0, processes=tuple(members)), assignment)
    assert (total.workload, total.source.value) == (RESTRICTED, "polled")
    assert (total.memory_total_unit_bytes, total.memory_missing) == (None, 3)  # memory n/a
    assert (total.io_read_bytes, total.io_write_bytes, total.io_missing) == (4096, 512, 2)
    assert total.cpu_s == pytest.approx(0.75)
    assert (total.cpu_missing, total.processes) == (1, 3)
