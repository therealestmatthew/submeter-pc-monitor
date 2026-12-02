"""Tests for the sampler: counters into deltas, new processes, pid reuse and gaps."""

from __future__ import annotations

import pytest
from builders import MB, proc, snap

from submeter.collector.sampler import Sampler
from submeter.core import models
from submeter.core.models import ProcessCounters, ProcessKey


def test_sampler_deltas_new_processes_and_pid_reuse() -> None:
    sampler = Sampler()
    assert sampler.ingest(snap(1000, [proc(1, 5.0), proc(2, 1.0)], busy=10)) is None
    batch = sampler.ingest(
        snap(
            1001,
            [
                proc(1, 5.4),
                proc(2, 3.0, started=1001),
                proc(3, 0.3, started=1000),
                proc(4, 7.0, started=50),
            ],
            busy=11.5,
        )
    )
    assert batch is not None and not batch.gap and batch.interval_s == 1.0
    by_pid = {sample.key.pid: sample for sample in batch.processes}
    assert by_pid[1].cpu_s == pytest.approx(0.4)
    assert (
        by_pid[2].cpu_s == 3.0 and by_pid[2].first_seen
    )  # same pid, new start time: a new process
    assert by_pid[3].cpu_s == 0.3  # born in this interval: all of its CPU belongs here
    assert by_pid[4].cpu_s == 0.0  # older than the last snapshot: no baseline yet
    assert batch.exited == (ProcessKey(pid=2, started=100),)
    assert batch.cpu_busy_s == pytest.approx(1.5) and batch.capped_deltas == 0


def test_sampler_records_a_gap_instead_of_a_spike() -> None:
    sampler = Sampler()
    sampler.ingest(snap(1000, [proc(1, 5.0)], mono=10).model_copy(update={"awake": 10.0}))
    batch = sampler.ingest(
        snap(4600, [proc(1, 5.2)], mono=3610).model_copy(update={"awake": 11.0})
    )  # an hour asleep: the clock that stops during suspend moved 1 s
    assert batch is not None and batch.gap and batch.interval_s == 3600
    assert batch.processes[0].cpu_s == 0.0 and batch.cpu_busy_s == 0.0


def tick(
    wall: float, clock: float, awake: float | None, *processes: ProcessCounters
) -> models.Snapshot:
    system = models.SystemCounters(
        logical_cores=4, cpu_busy_s=(clock,), memory_total_bytes=0, memory_available_bytes=0
    )
    return models.Snapshot(
        taken_at=wall, monotonic=clock, awake=awake, processes=processes, system=system
    )


def test_suspend_is_told_by_the_clock_that_stops_not_by_the_wall_clock() -> None:
    sampler = Sampler()
    sampler.ingest(tick(10_000, 100, 100))
    asleep = sampler.ingest(tick(6_400, 104, 101))  # 3 s asleep; wall clock stepped back an hour
    awake = sampler.ingest(tick(6_501, 105, 102))  # both clocks agree; wall clock stepped ahead
    assert asleep is not None and asleep.gap
    assert awake is not None and not awake.gap


def test_a_refused_then_readable_cpu_read_credits_zero() -> None:
    """R57: a None reading is no baseline, so the next reading is not credited whole."""
    sampler = Sampler()
    sampler.ingest(snap(1000, [proc(1, None)]))
    readable = sampler.ingest(snap(1001, [proc(1, 500.0)]))
    assert readable is not None and not readable.processes[0].first_seen
    assert readable.processes[0].cpu_s == 0.0  # not its lifetime 500 s
    later = sampler.ingest(snap(1002, [proc(1, 500.5)]))
    assert later is not None and later.processes[0].cpu_s == pytest.approx(0.5)
    refused = sampler.ingest(snap(1003, [proc(1, None)]))
    assert refused is not None and refused.processes[0].cpu_s is None


def test_an_unreadable_current_cpu_reading_gives_none() -> None:
    """I16: a process with no CPU reading now has no CPU figure for the interval, None and not 0,
    whatever its earlier reading and whether it was born in the interval or is older."""
    sampler = Sampler()
    sampler.ingest(snap(1000, [proc(1, 5.0), proc(2, None), proc(5, 1.0)]))
    batch = sampler.ingest(
        snap(
            1001,
            [
                proc(1, None),  # a reading, then none
                proc(2, None),  # none, then none
                proc(3, None, started=1001),  # born in the interval, no reading
                proc(4, None, started=50),  # older, seen for the first time, no reading
                proc(5, 1.25),
            ],
        )
    )
    assert batch is not None and not batch.gap
    assert {sample.key.pid: sample.cpu_s for sample in batch.processes} == {
        1: None,
        2: None,
        3: None,
        4: None,
        5: 0.25,
    }
    assert batch.capped_deltas == 0


def test_a_gap_batch_keeps_a_missing_cpu_reading_none() -> None:
    """I16 in a gap: the gap rule credits 0 to a process with a reading (R38, unchanged), and a
    process with no current reading has no CPU figure."""
    sampler = Sampler()
    sampler.ingest(snap(1000, [proc(1, 5.0), proc(2, None), proc(3, 2.0)]))
    batch = sampler.ingest(snap(1040, [proc(1, 6.0), proc(2, None), proc(3, None)]))  # 40 s
    assert batch is not None and batch.gap
    assert {sample.key.pid: sample.cpu_s for sample in batch.processes} == {
        1: 0.0,
        2: None,
        3: None,
    }
    assert batch.capped_deltas == 0


def test_a_delta_above_interval_times_cores_is_capped_and_counted() -> None:
    sampler = Sampler()
    sampler.ingest(snap(1000, [proc(1, 5.0), proc(2, 5.0)]))
    batch = sampler.ingest(snap(1002, [proc(1, 5.0 + 3 * 2 * 4), proc(2, 6.0)]))  # four cores
    assert batch is not None and batch.interval_s == 2.0 and batch.logical_cores == 4
    assert [sample.cpu_s for sample in batch.processes] == [8.0, 1.0]
    assert batch.capped_deltas == 1


def test_io_is_credited_as_the_delta_of_the_running_totals() -> None:
    """R110, sampler I/O delta. Mutant caught: I/O reported as the running total, not the delta.

    A total that goes down (a counter the system reset) credits 0, never a negative figure.
    """
    sampler = Sampler()
    sampler.ingest(snap(1000, [proc(1, 1.0, io_read_bytes=10_000, io_write_bytes=4_000)]))
    batch = sampler.ingest(snap(1001, [proc(1, 1.5, io_read_bytes=10_600, io_write_bytes=4_250)]))
    assert batch is not None
    (sample,) = batch.processes
    assert (sample.io_read_bytes, sample.io_write_bytes) == (600, 250)
    reset = sampler.ingest(snap(1002, [proc(1, 2.0, io_read_bytes=100, io_write_bytes=4_250)]))
    assert reset is not None
    assert (reset.processes[0].io_read_bytes, reset.processes[0].io_write_bytes) == (0, 0)


def test_optional_process_fields_reach_the_process_sample_but_not_the_gpu_counter() -> None:
    """PD-006: the GPU field is cumulative on the counters and an interval's on the sample."""
    fields: dict[str, object] = {
        "handles": 120,
        "system_process": False,
        "memory_total_unit_bytes": 7 * MB,
        "memory_total_unit_read_at": 999.5,
    }
    for extra in (fields, dict.fromkeys(fields)):
        sampler = Sampler()
        sampler.ingest(snap(1000, [proc(1, 1.0, gpu_engine_busy_s=(("3D", 10.0),), **extra)]))
        batch = sampler.ingest(
            snap(
                1001,
                [
                    proc(1, 2.0, gpu_engine_busy_s=(("3D", 12.5),), **extra),
                    proc(2, 0.5, started=1000, gpu_engine_busy_s=(("3D", 0.25),), **extra),
                ],
            )
        )
        assert batch is not None
        assert [sample.first_seen for sample in batch.processes] == [False, True]
        for sample in batch.processes:
            assert {name: getattr(sample, name) for name in fields} == extra
            assert sample.gpu_engine_busy_s is None
