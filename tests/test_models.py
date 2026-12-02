"""Tests for the records passed between layers. Run with: uv run pytest"""

from __future__ import annotations

from collections.abc import Callable, Mapping

import pytest
from builders import (
    DAY0,
    SECRET,
    batch,
    bucket,
    group_totals,
    proc,
    process,
    system_counters,
    workload_store,
)
from pydantic import BaseModel, ValidationError

from submeter.core.models import (
    Availability,
    Bucket,
    ProcessCounters,
    ProcessKey,
    ProcessSample,
    SampleBatch,
    Snapshot,
    Tier,
    WorkloadSample,
)

ENGINES = (("3D", 41.5), ("Copy", 2.0), ("VideoDecode", 0.5))  # sorted by engine type
ADAPTERS = (("GPU 0", 3 * 1024**3), ("GPU 1", 1024**3))  # sorted by adapter name


def assert_optional(make: Callable[..., BaseModel], values: Mapping[str, object]) -> None:
    """Each named field is None when left out, and holds the value it is given."""
    plain, filled = make(), make(**values)
    assert {name: getattr(plain, name) for name in values} == dict.fromkeys(values)
    assert {name: getattr(filled, name) for name in values} == dict(values)


def test_reprs_leave_out_the_command_line() -> None:
    cmdline = ("tool", "--api-key", SECRET)
    counters = ProcessCounters(
        key=ProcessKey(pid=1, started=1), cmdline=cmdline, cwd=SECRET, cpu_s=0.0, memory_bytes=0
    )
    assert SECRET not in repr(counters) and SECRET not in str(counters)
    assert not any(ProcessSample.model_fields[name].repr for name in ("cmdline", "cwd"))


def test_validation_errors_leave_out_the_command_line() -> None:
    with pytest.raises(ValidationError) as caught:
        ProcessCounters.model_validate(
            {"key": {"pid": 1, "started": 1}, "cwd": ("x", SECRET), "cpu_s": 0, "memory_bytes": 0}
        )
    assert SECRET not in str(caught.value)


def test_counters_carry_an_optional_child_time() -> None:
    key = ProcessKey(pid=1, started=1)
    assert ProcessCounters(key=key, cpu_s=0.0, memory_bytes=0).children_cpu_s is None
    counters = ProcessCounters(key=key, cpu_s=0.0, memory_bytes=0, children_cpu_s=2.5)
    assert counters.children_cpu_s == 2.5


# ---- the optional fields every later phase writes (R112); None means unavailable --------------
def test_system_counters_take_each_optional_field() -> None:
    """cpu_busy_s already holds busy seconds per core; these sit beside it."""
    values = {
        "cpu_idle_s": (5.0, 6.0),
        "cpu_interrupt_s": (0.25, 0.5),
        "cpu_dpc_s": (0.125, 0.0),
        "cpu_frequency_mhz": (3100.0, 2400.0),
        "cpu_base_frequency_mhz": (2900.0, 2100.0),
        "commit_used_bytes": 20 * 1024**3,
        "commit_limit_bytes": 40 * 1024**3,
        "page_reads": 1200,
        "page_writes": 300,
        "disk_queue_length": 1.5,
        "disk_latency_s": 0.004,
        "run_queue": 3,
        "on_battery": True,
        "gpu_engine_busy_s": ENGINES,
        "vram_used_bytes": ADAPTERS,
        "vram_total_bytes": (("GPU 0", 8 * 1024**3), ("GPU 1", 2 * 1024**3)),
    }
    assert_optional(system_counters, values)


def test_process_counters_take_each_optional_field() -> None:
    values = {
        "handles": 512,
        "system_process": True,
        "memory_total_unit_bytes": 80 * 1024**2,
        "memory_total_unit_read_at": DAY0 - 12.0,
        "gpu_engine_busy_s": ENGINES,
    }
    assert_optional(lambda **extra: proc(1, 1.0, **extra), values)


def test_process_sample_takes_each_optional_field() -> None:
    values = {
        "handles": 512,
        "system_process": False,
        "memory_total_unit_bytes": 80 * 1024**2,
        "memory_total_unit_read_at": DAY0 - 12.0,
        "gpu_engine_busy_s": ENGINES,
    }
    assert_optional(lambda **extra: process(1, 1.0, **extra), values)


def test_sample_batch_takes_each_optional_field() -> None:
    values = {
        "cpu_busy_per_core_s": (0.5, 1.25),
        "awake_s": 1.5,
        "capped_deltas": 2,
        "start_unread_processes": 4,
        "clock_step": True,
        "expected_interval_s": 2.0,
        "boot_id": "0b5e6f2a-3c41-4d7e-9a18-5f2c7b9d0e64",
    }
    assert_optional(lambda **extra: batch(DAY0, 2.0, **extra), values)
    # C4: the machine total stays a float beside the per-core figures
    assert SampleBatch.model_fields["cpu_busy_s"].annotation is float
    assert isinstance(batch(DAY0, 2.0, cpu_busy_s=1.75).cpu_busy_s, float)


def test_workload_sample_takes_each_optional_field() -> None:
    values = {
        "awake_s": 1.5,
        "memory_total_unit_bytes": 300 * 1024**2,
        "memory_total_unit_age_s": 12.0,
        "gpu_engine_busy_s": ENGINES,
        "io_missing": 1,
        "memory_missing": 2,
        "gpu_missing": 3,
        "cpu_missing": 4,
    }
    assert_optional(lambda **extra: workload_store(DAY0, 1.0, 2.0, **extra), values)
    assert workload_store(DAY0, 1.0, 2.0).gap is False
    assert workload_store(DAY0, 1.0, 2.0, gap=True).gap is True


def test_bucket_takes_each_optional_field() -> None:
    values = {
        "awake_s": 3500.0,
        "memory_total_unit_max": 300 * 1024**2,
        "memory_total_unit_mean": 250.5 * 1024**2,
        "memory_total_unit_age_s": 30.0,
        "gpu_engine_percent_max": ENGINES,
        "gpu_engine_percent_mean": (("3D", 12.5), ("Copy", 0.5), ("VideoDecode", 0.25)),
        "io_missing": 5,
        "cpu_missing": 6,
    }
    assert_optional(bucket, values)


def test_a_workload_and_a_bucket_cpu_may_be_unavailable() -> None:
    """I15 and I16: None, not 0, where no process gave a CPU reading; the field is required."""
    assert workload_store(DAY0, None, 2.0).cpu_s is None
    unread = bucket(cpu_s=None, cpu_missing=3)
    assert (unread.cpu_s, unread.cpu_missing) == (None, 3)
    assert bucket().cpu_missing is None
    assert Bucket.model_fields["cpu_s"].is_required()
    assert WorkloadSample.model_fields["cpu_s"].is_required()


def test_unavailable_is_none_on_the_figures_a_process_may_not_give() -> None:
    """R42, R46 and I16: None, not 0, where no process gave the figure; the field is required."""
    unread = {"io_read_bytes": None, "io_write_bytes": None, "memory_bytes": None}
    sample = workload_store(DAY0, 1.0, 2.0, **unread)
    assert (sample.io_read_bytes, sample.io_write_bytes, sample.memory_bytes) == (None,) * 3
    assert process(1, None).cpu_s is None
    gauges = {"memory_min": None, "memory_max": None, "memory_mean": None, "memory_last": None}
    assert bucket(io_read_bytes=None, io_write_bytes=None, **gauges).io_read_bytes is None
    for name in ("cpu_s", "io_read_bytes", "io_write_bytes", "memory_bytes"):
        assert WorkloadSample.model_fields[name].is_required(), name


def test_group_totals_take_each_optional_field() -> None:
    values = {"processes_started": 7, "processes_active": 3, "peak_commit_bytes": 2 * 1024**3}
    assert_optional(group_totals, values)


def test_snapshot_takes_each_optional_field() -> None:
    values = {
        "boot_id": "0b5e6f2a-3c41-4d7e-9a18-5f2c7b9d0e64",
        "start_unread_processes": 2,
        "started_per_s": 100,
    }
    fields: dict[str, object] = {"taken_at": DAY0, "monotonic": 5.0, "processes": ()}
    fields["system"] = system_counters()
    assert_optional(lambda **extra: Snapshot.model_validate(fields | extra), values)
    assert Snapshot.model_validate(fields).started_origin_s == 0.0  # Linux: ticks from boot


def test_a_start_stamp_is_an_integer_and_a_cpu_reading_may_be_unavailable() -> None:
    """R56 and R57: no fractional stamp is taken, and None stands for a refused CPU read."""
    assert ProcessKey(pid=1, started=134_397_792_001_234_567).started == 134_397_792_001_234_567
    with pytest.raises(ValidationError):
        ProcessKey(pid=1, started=100.5)
    assert proc(1, None).cpu_s is None


def test_availability_has_opaque() -> None:
    assert Availability("opaque") is Availability.OPAQUE


def test_tier_has_raw_and_hour_only() -> None:
    """R145: the store keeps raw samples and hourly buckets, and no minute tier."""
    assert [t.value for t in Tier] == ["raw", "hour"]
