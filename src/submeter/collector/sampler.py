"""Turn cumulative counters into what happened during each interval.

Providers hand over running totals. The sampler keeps the previous snapshot,
subtracts, and returns one batch per interval. Because it works from totals,
a change of cadence never loses or invents CPU time: a longer interval simply
carries a larger delta.

Four cases need care, and each is handled here and nowhere else:
- a process seen for the first time, whose whole CPU time belongs to this
  interval if it was born during it, and to no interval if it is older; its
  start stamp is placed on the interval clock, the boot clock on Linux, so a
  wall-clock step does not change the answer there;
- a pid that has been reused, which is a different process because identity
  is pid plus start time;
- a CPU reading that is None, which is no baseline: the process is credited 0
  for the interval on either side of it, as an older process seen for the first
  time is (R57);
- a sleep or stall, where the interval was not observed and must be recorded
  as a gap instead of one enormous sample.

Every credited CPU delta is capped at the interval times the logical cores, and
the batch counts the capped samples.

The optional per-process gauges and stamps are copied to the sample as read. The
GPU busy seconds are not: the counters hold a cumulative figure and the sample an
interval's, and the delta waits for the GPU cadence (P5-W2-T2), so the sample's
GPU field stays None, unavailable (PD-006).
"""

from __future__ import annotations

from submeter.core.models import (
    ProcessCounters,
    ProcessKey,
    ProcessSample,
    SampleBatch,
    Snapshot,
)

BORN_SLACK_S = 1.0  # a process that started this close before the last snapshot counts as new


def _delta(now: int | None, before: int | None) -> int | None:
    if now is None or before is None:
        return None
    return max(0, now - before)


def _zero(value: int | None) -> int | None:
    return None if value is None else 0


def _born_since(now: ProcessCounters, snapshot: Snapshot, previous: Snapshot) -> bool:
    """True when the process started during the interval, by the interval clock."""
    if snapshot.started_per_s is None:  # the stamps cannot be placed: treat it as older
        return False
    started = snapshot.started_origin_s + now.key.started / snapshot.started_per_s
    return started >= previous.monotonic - BORN_SLACK_S


class Sampler:
    def __init__(self, *, gap_after_s: float = 30.0, suspend_slack_s: float = 2.0) -> None:
        self._gap_after_s = gap_after_s
        self._suspend_slack_s = suspend_slack_s
        self._previous: Snapshot | None = None
        self._known: dict[ProcessKey, ProcessCounters] = {}

    def ingest(self, snapshot: Snapshot) -> SampleBatch | None:
        """Return the batch for the interval ending here. The first call returns None."""
        previous, known = self._previous, self._known
        self._previous = snapshot
        self._known = {process.key: process for process in snapshot.processes}
        if previous is None:
            return None

        elapsed = snapshot.monotonic - previous.monotonic
        wall = snapshot.taken_at - previous.taken_at
        asleep = 0.0  # how far the interval clock ran ahead of the clock that stops in suspend
        if snapshot.awake is not None and previous.awake is not None:
            asleep = elapsed - (snapshot.awake - previous.awake)
        gap = elapsed <= 0 or elapsed > self._gap_after_s or asleep > self._suspend_slack_s
        busy = sum(snapshot.system.cpu_busy_s) - sum(previous.system.cpu_busy_s)
        interval_s = max(elapsed, wall) if gap else elapsed
        limit = interval_s * snapshot.system.logical_cores
        samples: list[ProcessSample] = []
        capped = 0
        for process in snapshot.processes:
            before = known.get(process.key)
            cpu_s, read, write = self._credit(process, before, snapshot, previous, gap)
            if cpu_s > limit:
                cpu_s, capped = limit, capped + 1
            samples.append(self._sample(process, before, cpu_s, read, write))
        return SampleBatch(
            taken_at=snapshot.taken_at,
            interval_s=interval_s,
            gap=gap,
            processes=tuple(samples),
            exited=tuple(key for key in known if key not in self._known),
            logical_cores=snapshot.system.logical_cores,
            cpu_busy_s=0.0 if gap else max(0.0, busy),
            memory_available_bytes=snapshot.system.memory_available_bytes,
            capped_deltas=capped,
            start_unread_processes=snapshot.start_unread_processes,
            boot_id=snapshot.boot_id,
        )

    @staticmethod
    def _credit(
        now: ProcessCounters,
        before: ProcessCounters | None,
        snapshot: Snapshot,
        previous: Snapshot,
        gap: bool,
    ) -> tuple[float, int | None, int | None]:
        """The CPU seconds and I/O bytes the process is credited with for this interval."""
        if gap:
            return 0.0, _zero(now.io_read_bytes), _zero(now.io_write_bytes)
        if before is not None:
            cpu_s = 0.0  # a None on either side is no baseline
            if now.cpu_s is not None and before.cpu_s is not None:
                cpu_s = max(0.0, now.cpu_s - before.cpu_s)
            read = _delta(now.io_read_bytes, before.io_read_bytes)
            return cpu_s, read, _delta(now.io_write_bytes, before.io_write_bytes)
        if _born_since(now, snapshot, previous):
            return now.cpu_s or 0.0, now.io_read_bytes, now.io_write_bytes
        return 0.0, _zero(now.io_read_bytes), _zero(now.io_write_bytes)

    @staticmethod
    def _sample(
        now: ProcessCounters,
        before: ProcessCounters | None,
        cpu_s: float,
        read: int | None,
        write: int | None,
    ) -> ProcessSample:
        return ProcessSample(
            key=now.key,
            parent_pid=now.parent_pid,
            exe=now.exe,
            name=now.name,
            cmdline=now.cmdline,
            cwd=now.cwd,
            cpu_s=cpu_s,
            io_read_bytes=read,
            io_write_bytes=write,
            memory_bytes=now.memory_bytes,
            threads=now.threads,
            first_seen=before is None,
            restricted=now.restricted,
            handles=now.handles,
            system_process=now.system_process,
            memory_total_unit_bytes=now.memory_total_unit_bytes,
            memory_total_unit_read_at=now.memory_total_unit_read_at,
        )
