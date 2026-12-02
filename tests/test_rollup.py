"""Tests for the rollups: buckets, merges and the percentiles they keep."""

from __future__ import annotations

import random
from pathlib import Path

import pytest
from builders import (
    DAY0,
    HOUR,
    MB,
    batch,
    bucket,
    workload,
    workload_cpu_total,
    workload_store,
)

from submeter.store.raw import RawFile
from submeter.store.rollup import cores_percentile, merge, roll_up, well_covered


def test_rollups_reproduce_totals_and_percentiles() -> None:
    rng = random.Random(5)
    samples = [
        workload(DAY0 + second, rng.random() * 4, memory=int((200 + rng.random() * 50) * MB))
        for second in range(3600)
    ]
    minutes = roll_up(samples, width_s=60, logical_cores=16)
    hour = merge(minutes, start=DAY0, width_s=3600)
    direct = roll_up(samples, width_s=3600, logical_cores=16)[0]
    assert len(minutes) == 60 and minutes[0].covered_s == 60 and well_covered(hour)
    assert hour.cpu_s == pytest.approx(workload_cpu_total(samples))
    assert hour.cpu_s == pytest.approx(direct.cpu_s) and hour.memory_mean == pytest.approx(
        direct.memory_mean
    )
    assert (hour.memory_min, hour.memory_max) == (direct.memory_min, direct.memory_max)
    assert cores_percentile(hour, 95) == pytest.approx(cores_percentile(direct, 95))
    with pytest.raises(ValueError, match="different series"):
        merge(
            [minutes[0], minutes[1].model_copy(update={"series": "other"})],
            start=DAY0,
            width_s=3600,
        )


def test_one_hour_read_and_rolled_up_matches_the_whole_day_rollup(tmp_path: Path) -> None:
    """R53: the reader and roll_up put a sample in the bucket that holds its end."""
    raw, written, at = RawFile(tmp_path / "day.db"), [], DAY0 + 0.3 * 5.0
    while at < DAY0 + 4 * HOUR:
        written.append(workload_store(at, 5.0, 5.0))  # exactly one core, first tick 0.3 x 5 s late
        raw.write(batch(at, 5.0), written[-1:], {})
        at += 5.0
    hour = DAY0 + 2 * HOUR
    read = RawFile.workload_samples(raw.path, hour, hour + HOUR)
    buckets = roll_up(read, width_s=HOUR, logical_cores=8)
    raw.close()
    whole_day = [b for b in roll_up(written, width_s=HOUR, logical_cores=8) if b.start == hour]
    assert [(b.start - hour, b.cpu_s) for b in buckets] == [(0.0, HOUR)]
    assert buckets == whole_day


def test_a_bucket_keeps_its_interval_bounds_and_capacity_in_core_seconds() -> None:
    """R94: merging across a core-count change keeps the capacity of each part."""
    mixed = [workload_store(DAY0 + 1, 1.0, 1.0), workload_store(DAY0 + 6, 5.0, 5.0)]
    four = roll_up(mixed, width_s=HOUR, logical_cores=4)[0]
    eight = roll_up([workload_store(DAY0 + HOUR + 5, 5.0, 5.0)], width_s=HOUR, logical_cores=8)[0]
    merged = merge([four, eight], start=DAY0, width_s=2 * HOUR)
    assert merged.capacity_core_s == four.covered_s * 4 + eight.covered_s * 8 == 64.0
    assert (four.interval_min_s, four.interval_max_s) == (1.0, 5.0)
    assert (merged.interval_min_s, merged.interval_max_s) == (1.0, 5.0)


def test_histograms_and_active_seconds_are_weighted_by_time() -> None:
    """R110, rollup time-weighted histograms and active seconds. Mutants caught: each sample
    weighing 1 in the cores histogram, not its seconds; active seconds never counted; a sample
    under the active share (0.5% of a core) counted as active.

    Nine seconds at one core outweigh one second at three, so the upper quartile, above ten
    seconds of near idle, is about one core.
    """
    samples = [
        workload_store(DAY0 + 9, 9.0, 9.0),  # one core for 9 s
        workload_store(DAY0 + 10, 3.0, 1.0),  # three cores for 1 s
        workload_store(DAY0 + 20, 0.01, 10.0),  # 0.1% of a core for 10 s: not active
    ]
    (hour,) = roll_up(samples, width_s=HOUR, logical_cores=8)
    assert hour.covered_s == 20.0 and sum(hour.cores_hist) == pytest.approx(20.0)
    upper_quartile = cores_percentile(hour, 75)  # each sample weighing 1: about three cores
    assert upper_quartile is not None and 0.85 <= upper_quartile <= 1.2
    assert hour.active_s == 10.0


def test_a_bucket_is_well_covered_from_half_its_width() -> None:
    """R110, well_covered. Mutant caught: every bucket counted as well covered."""
    assert well_covered(bucket(covered_s=HOUR / 2))
    assert not well_covered(bucket(covered_s=HOUR / 2 - 1))
    assert not well_covered(bucket(covered_s=0.75 * HOUR), minimum=0.8)


def test_a_bucket_over_none_and_int_samples_keeps_the_missing_count() -> None:
    """R42 and I15: a None is never summed as 0; the bucket counts the members missing it."""
    unread: dict[str, object] = {"io_read_bytes": None, "io_write_bytes": None}
    samples = [
        workload_store(DAY0 + 1, 1.0, 1.0, io_read_bytes=100, io_write_bytes=10, io_missing=0),
        workload_store(DAY0 + 2, 1.0, 1.0, processes=3, io_missing=3, **unread),
        workload_store(DAY0 + 3, 1.0, 1.0, io_read_bytes=50, io_write_bytes=5, io_missing=1),
    ]
    (partial,) = roll_up(samples, width_s=HOUR, logical_cores=8)
    assert (partial.io_read_bytes, partial.io_write_bytes, partial.io_missing) == (150, 15, 4)
    later = [workload_store(DAY0 + HOUR + 1, 1.0, 1.0, processes=2, io_missing=2, **unread)]
    (unavailable,) = roll_up(later, width_s=HOUR, logical_cores=8)
    assert (unavailable.io_read_bytes, unavailable.io_write_bytes) == (None, None)
    assert unavailable.io_missing == 2
    merged = merge([partial, unavailable], start=DAY0, width_s=2 * HOUR)
    assert (merged.io_read_bytes, merged.io_write_bytes, merged.io_missing) == (150, 15, 6)
    alone = merge([unavailable], start=DAY0 + HOUR, width_s=HOUR)
    assert (alone.io_read_bytes, alone.io_missing) == (None, 2)
    # A sample with no growth-unit memory leaves the memory gauges to the samples that have it.
    gauged = [workload_store(DAY0 + 1, 1.0, 1.0, memory_bytes=None), *samples[:1]]
    (bucket,) = roll_up(gauged, width_s=HOUR, logical_cores=8)
    assert (bucket.memory_min, bucket.memory_max, bucket.memory_mean) == (100, 100, 100.0)
    (none,) = roll_up(gauged[:1], width_s=HOUR, logical_cores=8)
    assert (none.memory_min, none.memory_max, none.memory_mean, none.memory_last) == (None,) * 4


def test_a_bucket_whose_samples_have_no_cpu_reading_is_unavailable() -> None:
    """I15, I16 and the owner's decision of 2026-12-02: a bucket with no CPU reading is stored
    as unavailable with its missing count, and a sample with no CPU figure adds nothing to the
    active time or the cores histogram, though its seconds are covered."""
    unread = [
        workload_store(DAY0 + 1, None, 1.0, processes=2, cpu_missing=2),
        workload_store(DAY0 + 3, None, 2.0, processes=3, cpu_missing=3),
    ]
    (none,) = roll_up(unread, width_s=HOUR, logical_cores=8)
    assert (none.cpu_s, none.cpu_missing, none.active_s) == (None, 5, 0.0)
    assert sum(none.cores_hist) == 0 and cores_percentile(none, 95) is None
    assert (none.covered_s, none.samples) == (3.0, 2)
    read = workload_store(DAY0 + 4, 1.0, 1.0, cpu_missing=0)
    (mixed,) = roll_up([*unread, read], width_s=HOUR, logical_cores=8)
    assert (mixed.cpu_s, mixed.cpu_missing, mixed.active_s, mixed.covered_s) == (1.0, 5, 1.0, 4.0)
    assert sum(mixed.cores_hist) == pytest.approx(1.0)
    # CQ-26: a sample that kept no count adds all its processes when it has no CPU figure, and
    # nothing when it has one.
    uncounted = [
        workload_store(DAY0 + 5, None, 1.0, processes=4),
        workload_store(DAY0 + 6, 0.5, 1.0, processes=7),
    ]
    (counted,) = roll_up(uncounted, width_s=HOUR, logical_cores=8)
    assert (counted.cpu_s, counted.cpu_missing) == (0.5, 4)
    (counted_none,) = roll_up(uncounted[:1], width_s=HOUR, logical_cores=8)
    assert (counted_none.cpu_s, counted_none.cpu_missing) == (None, 4)
    later = [workload_store(DAY0 + HOUR + 1, None, 1.0, processes=2, cpu_missing=2)]
    (next_hour,) = roll_up(later, width_s=HOUR, logical_cores=8)
    merged = merge([mixed, next_hour], start=DAY0, width_s=2 * HOUR)
    assert (merged.cpu_s, merged.cpu_missing) == (1.0, 7)
    alone = merge([next_hour], start=DAY0 + HOUR, width_s=HOUR)
    assert (alone.cpu_s, alone.cpu_missing) == (None, 2)
    assert merge([none], start=DAY0, width_s=HOUR).cpu_s is None
