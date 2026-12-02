"""Fold samples into buckets, and buckets into larger buckets, without losing the totals.

A bucket keeps sums for counters, the minimum, maximum, time-weighted mean and
last value for gauges, a time-weighted histogram for cores in use and for
memory, and how many seconds it really covers. That is enough to merge any
number of buckets exactly: a week's CPU-hours is a sum of sums, and a week's
95th percentile is read from merged bins.

The same functions build hourly buckets from raw samples, and merge() combines
buckets into wider steps. Nothing here touches a file.
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Sequence

from submeter.core import histogram
from submeter.core.models import Bucket, WorkloadSample


def bucket_start(timestamp: float, width_s: float) -> float:
    return math.floor(timestamp / width_s) * width_s


def _plus[N: (int, float)](total: N | None, part: N | None) -> N | None:
    """A sum that keeps None for no figure at all, never taking None as 0 (I15)."""
    if part is None:
        return total
    return part if total is None else total + part


def _io_missing(sample: WorkloadSample) -> int:
    """The sample's processes with no I/O reading; all of them when its I/O is None and no
    count was kept with it."""
    if sample.io_missing is not None:
        return sample.io_missing
    unread = sample.io_read_bytes is None or sample.io_write_bytes is None
    return sample.processes if unread else 0


def _cpu_missing(sample: WorkloadSample) -> int:
    """The sample's processes with no CPU reading; all of them when its CPU is None and no
    count was kept with it (CQ-26)."""
    if sample.cpu_missing is not None:
        return sample.cpu_missing
    return sample.processes if sample.cpu_s is None else 0


class SeriesAccumulator:
    """Collects the samples of one series that fall inside one bucket."""

    def __init__(
        self,
        *,
        series: str,
        start: float,
        width_s: float,
        logical_cores: int,
        epoch: int = 0,
        active_share: float = 0.005,
    ) -> None:
        self._series, self._start, self._width_s = series, start, width_s
        self._logical_cores, self._epoch, self._active_share = logical_cores, epoch, active_share
        self._covered_s = self._active_s = self._memory_weighted = 0.0
        self._memory_s = 0.0  # the seconds with a growth-unit memory reading
        self._samples = self._started = self._processes_max = self._io_missing = 0
        self._cpu_missing = 0
        self._cpu_s: float | None = None
        self._read: int | None = None
        self._write: int | None = None
        self._memory_min: int | None = None
        self._memory_max: int | None = None
        self._memory_last: int | None = None
        self._interval_min: float | None = None
        self._interval_max: float | None = None
        self._cores = histogram.empty(histogram.CORES)
        self._memory = histogram.empty(histogram.MEMORY)

    def add(self, sample: WorkloadSample) -> None:
        interval = sample.interval_s
        if interval <= 0:
            return
        cores = None if sample.cpu_s is None else sample.cpu_s / interval
        self._covered_s += interval
        self._samples += 1
        self._interval_min = min(interval, self._interval_min or interval)
        self._interval_max = max(interval, self._interval_max or interval)
        self._cpu_s = _plus(self._cpu_s, sample.cpu_s)
        self._cpu_missing += _cpu_missing(sample)
        self._read = _plus(self._read, sample.io_read_bytes)
        self._write = _plus(self._write, sample.io_write_bytes)
        self._io_missing += _io_missing(sample)
        self._started += sample.started
        self._processes_max = max(self._processes_max, sample.processes)
        if cores is not None:  # no CPU figure: no active time and no weight in the histogram
            self._count_cores(cores, interval)
        memory = sample.memory_bytes
        if memory is None:  # no growth-unit reading: the gauges keep the samples that have one
            return
        self._memory_s += interval
        self._memory_weighted += memory * interval
        self._memory_max = memory if self._memory_max is None else max(self._memory_max, memory)
        self._memory_min = memory if self._memory_min is None else min(self._memory_min, memory)
        self._memory_last = memory
        histogram.add(self._memory, histogram.MEMORY, memory, interval)

    def _count_cores(self, cores: float, interval: float) -> None:
        """Count a sample's cores in use in the active time and the cores histogram."""
        if cores >= self._active_share:
            self._active_s += interval
        histogram.add(self._cores, histogram.CORES, cores, interval)

    def close(self) -> Bucket | None:
        """The finished bucket, or None if nothing was observed."""
        if self._samples == 0:
            return None
        return Bucket(
            series=self._series,
            start=self._start,
            width_s=self._width_s,
            covered_s=self._covered_s,
            samples=self._samples,
            active_s=self._active_s,
            cpu_s=self._cpu_s,
            io_read_bytes=self._read,
            io_write_bytes=self._write,
            started=self._started,
            memory_min=self._memory_min,
            memory_max=self._memory_max,
            memory_mean=self._memory_weighted / self._memory_s if self._memory_s else None,
            memory_last=self._memory_last,
            processes_max=self._processes_max,
            cores_hist=tuple(self._cores),
            memory_hist=tuple(self._memory),
            logical_cores=self._logical_cores,
            capacity_core_s=self._covered_s * self._logical_cores,
            interval_min_s=self._interval_min,
            interval_max_s=self._interval_max,
            epoch=self._epoch,
            io_missing=self._io_missing,
            cpu_missing=self._cpu_missing,
        )


def roll_up(
    samples: Iterable[WorkloadSample],
    *,
    width_s: float,
    logical_cores: int,
    epoch: int = 0,
) -> list[Bucket]:
    """Group samples by workload and bucket, and return the finished buckets in time order."""
    open_buckets: dict[tuple[float, str], SeriesAccumulator] = {}
    for sample in samples:
        start = bucket_start(sample.taken_at, width_s)
        accumulator = open_buckets.get((start, sample.workload))
        if accumulator is None:
            accumulator = SeriesAccumulator(
                series=sample.workload,
                start=start,
                width_s=width_s,
                logical_cores=logical_cores,
                epoch=epoch,
            )
            open_buckets[(start, sample.workload)] = accumulator
        accumulator.add(sample)
    closed = (open_buckets[key].close() for key in sorted(open_buckets))
    return [bucket for bucket in closed if bucket is not None]


def merge(buckets: Sequence[Bucket], *, start: float, width_s: float) -> Bucket:
    """Combine buckets of one series into one wider bucket. Sums stay sums."""
    if not buckets:
        raise ValueError("nothing to merge")
    if len({bucket.series for bucket in buckets}) != 1:
        raise ValueError("buckets of different series cannot be merged")
    ordered = sorted(buckets, key=lambda bucket: bucket.start)
    covered = sum(bucket.covered_s for bucket in ordered)
    cores = ordered[0].cores_hist
    memory = ordered[0].memory_hist
    for bucket in ordered[1:]:
        cores = histogram.merge(cores, bucket.cores_hist)
        memory = histogram.merge(memory, bucket.memory_hist)
    latest = ordered[-1]
    lows = [b.interval_min_s for b in ordered if b.interval_min_s is not None]
    highs = [b.interval_max_s for b in ordered if b.interval_max_s is not None]
    read: int | None = None
    write: int | None = None
    missing: int | None = None
    cpu: float | None = None
    cpu_missing: int | None = None
    for bucket in ordered:
        read, write = _plus(read, bucket.io_read_bytes), _plus(write, bucket.io_write_bytes)
        missing = _plus(missing, bucket.io_missing)
        cpu, cpu_missing = _plus(cpu, bucket.cpu_s), _plus(cpu_missing, bucket.cpu_missing)
    # The memory histogram's weight is the seconds that had a memory reading, so the mean of
    # means stays exact when some buckets, or some of their samples, had none.
    means = [
        (bucket.memory_mean, sum(bucket.memory_hist) or bucket.covered_s)
        for bucket in ordered
        if bucket.memory_mean is not None
    ]
    memory_s = sum(weight for _, weight in means)
    lows_memory = [bucket.memory_min for bucket in ordered if bucket.memory_min is not None]
    highs_memory = [bucket.memory_max for bucket in ordered if bucket.memory_max is not None]
    lasts = [bucket.memory_last for bucket in ordered if bucket.memory_last is not None]
    return Bucket(
        series=latest.series,
        start=start,
        width_s=width_s,
        covered_s=covered,
        samples=sum(bucket.samples for bucket in ordered),
        active_s=sum(bucket.active_s for bucket in ordered),
        cpu_s=cpu,
        io_read_bytes=read,
        io_write_bytes=write,
        started=sum(bucket.started for bucket in ordered),
        memory_min=min(lows_memory, default=None),
        memory_max=max(highs_memory, default=None),
        memory_mean=sum(mean * weight for mean, weight in means) / memory_s if means else None,
        memory_last=lasts[-1] if lasts else None,
        processes_max=max(bucket.processes_max for bucket in ordered),
        cores_hist=cores,
        memory_hist=memory,
        logical_cores=latest.logical_cores,
        capacity_core_s=sum(bucket.capacity_core_s for bucket in ordered),
        interval_min_s=min(lows, default=None),
        interval_max_s=max(highs, default=None),
        epoch=latest.epoch,
        io_missing=missing,
        cpu_missing=cpu_missing,
    )


def cores_percentile(bucket: Bucket, q: float) -> float | None:
    return histogram.percentile(bucket.cores_hist, histogram.CORES, q)


def memory_percentile(bucket: Bucket, q: float) -> float | None:
    return histogram.percentile(bucket.memory_hist, histogram.MEMORY, q)


def well_covered(bucket: Bucket, minimum: float = 0.5) -> bool:
    """Whether enough of the bucket was observed for baselines and trends to use it."""
    return bucket.covered_s >= minimum * bucket.width_s
