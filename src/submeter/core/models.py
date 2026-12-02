"""The records that cross a boundary: provider to sampler, sampler to store, store to reader.

Every record is frozen and rejects unknown fields, so it cannot be changed
after it is made and a misspelt field fails loudly instead of being dropped.
These classes are the contract between the collector, the server and the CLI.
Nothing here does any work; behaviour lives in the modules that use them.

A field for a metric the system may not deliver is optional, and None means
unavailable, never zero. A figure kept per logical core is a tuple indexed by
logical processor. A figure kept per GPU engine type or per adapter is a tuple
of (name, value) pairs sorted by name, because a frozen record holds no dict.
"""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field

type PerCore = tuple[float, ...]
type ByEngine = tuple[tuple[str, float], ...]
type ByAdapter = tuple[tuple[str, int], ...]


class Record(BaseModel):
    """Base for every record: immutable, and strict about its fields."""

    model_config = ConfigDict(extra="forbid", frozen=True, hide_input_in_errors=True)


class Availability(StrEnum):
    FULL = "full"
    PARTIAL = "partial"
    UNAVAILABLE = "unavailable"
    OPAQUE = "opaque"  # one process holds work it does not show, such as the WSL2 VM


class AccountingSource(StrEnum):
    """How a workload's numbers were obtained, shown beside every total."""

    KERNEL = "kernel"
    POLLED = "polled"
    COUNTERS = "counters"
    PARTIAL = "partial"


class Severity(StrEnum):
    INFO = "info"
    WARNING = "warning"
    SERIOUS = "serious"
    CRITICAL = "critical"


class Confidence(StrEnum):
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"


class Tier(StrEnum):
    RAW = "raw"
    HOUR = "hour"


class Capability(Record):
    """What one provider can deliver at the current privilege level."""

    name: str
    status: Availability
    note: str = ""


class ProcessKey(Record):
    """A process is identified by pid plus start time, never by pid alone.

    started is the platform's integer start stamp: on Linux the clock ticks from boot to the
    start, field 22 of /proc/PID/stat, read with the Snapshot's boot_id; on Windows CreateTime,
    the FILETIME integer of 100 ns units since 1601 in UTC. A process whose start time cannot
    be read has no key: it is only counted in Snapshot.start_unread_processes (I42 (b)).
    """

    pid: int
    started: int


class ProcessCounters(Record):
    """Cumulative counters and current gauges for one process, as a provider read them."""

    key: ProcessKey
    parent_pid: int | None = None
    exe: str = ""  # the executable's file name where readable, else the process name
    name: str = ""
    cmdline: tuple[str, ...] | None = Field(default=None, repr=False)
    cwd: str | None = Field(default=None, repr=False)
    cpu_s: float | None  # None: the read was refused or failed, never a stand-in 0
    children_cpu_s: float | None = None  # Linux cutime + cstime of reaped children; not read yet
    io_read_bytes: int | None = None
    io_write_bytes: int | None = None
    memory_bytes: int
    threads: int | None = None
    restricted: bool = False
    handles: int | None = None
    system_process: bool | None = None  # the kernel's own work: System on Windows, kthreads
    memory_total_unit_bytes: int | None = None  # USS, or PSS on Linux: adds across processes
    memory_total_unit_read_at: float | None = None  # wall-clock time of that slow reading
    gpu_engine_busy_s: ByEngine | None = None  # cumulative busy seconds per engine type


class SystemCounters(Record):
    """Machine-wide counters and gauges. Every per-core tuple has one entry per logical core.

    The seconds, page counts and GPU busy seconds are cumulative; the rest are gauges read now.
    """

    logical_cores: int
    cpu_busy_s: PerCore
    memory_total_bytes: int
    memory_available_bytes: int
    cpu_idle_s: PerCore | None = None
    cpu_interrupt_s: PerCore | None = None
    cpu_dpc_s: PerCore | None = None  # deferred procedure calls; Windows only
    cpu_frequency_mhz: PerCore | None = None
    cpu_base_frequency_mhz: PerCore | None = None
    commit_used_bytes: int | None = None
    commit_limit_bytes: int | None = None
    page_reads: int | None = None  # read operations from the paging files, cumulative
    page_writes: int | None = None  # write operations to the paging files, cumulative
    disk_queue_length: float | None = None
    disk_latency_s: float | None = None  # mean time per transfer
    run_queue: int | None = None  # threads ready to run and waiting for a core
    on_battery: bool | None = None
    gpu_engine_busy_s: ByEngine | None = None
    vram_used_bytes: ByAdapter | None = None
    vram_total_bytes: ByAdapter | None = None


class Snapshot(Record):
    """Everything one provider call returned, stamped with both clocks.

    started_per_s and started_origin_s place a start stamp on the interval clock, at
    started_origin_s + started / started_per_s. On Linux the stamps count clock ticks from boot,
    as CLOCK_BOOTTIME does, so the origin is 0. On Windows CreateTime is wall-clock time, so the
    origin is where 1601 falls on the interval clock as this snapshot read it, and a wall-clock
    step moves it (CQ-11). started_per_s is None when the stamps cannot be placed.
    """

    taken_at: float
    monotonic: float  # the interval clock, which counts suspend: CLOCK_BOOTTIME, QPC on Windows
    processes: tuple[ProcessCounters, ...]
    system: SystemCounters
    awake: float | None = None  # a clock that stops during suspend; None when it was not read
    boot_id: str | None = None  # Linux: the boot the start stamps count from; None on Windows
    start_unread_processes: int | None = None  # processes left out: no start time, no key
    started_per_s: int | None = None  # start-stamp units per second
    started_origin_s: float = 0.0  # the interval clock's reading at start stamp 0


class ProcessSample(Record):
    """What one process did during one interval. cpu_s and the I/O fields are deltas.

    memory_bytes is the growth unit: private bytes on Windows, RSS plus swap on Linux. The
    total unit, USS or PSS, is a separate figure with the time it was read.
    """

    key: ProcessKey
    parent_pid: int | None
    exe: str
    name: str = ""
    cmdline: tuple[str, ...] | None = Field(repr=False)
    cwd: str | None = Field(repr=False)
    cpu_s: float | None  # None: no CPU reading this interval, counted as missing (I16)
    io_read_bytes: int | None
    io_write_bytes: int | None
    memory_bytes: int
    threads: int | None
    first_seen: bool
    restricted: bool
    handles: int | None = None
    system_process: bool | None = None
    memory_total_unit_bytes: int | None = None  # a gauge, as last read, not a delta
    memory_total_unit_read_at: float | None = None
    gpu_engine_busy_s: ByEngine | None = None  # busy seconds per engine type in this interval


class SampleBatch(Record):
    """One interval of the whole machine. When gap is true the interval was not observed.

    cpu_busy_s is the machine's busy seconds summed over its cores; cpu_busy_per_core_s holds
    the same seconds per logical core.
    """

    taken_at: float
    interval_s: float
    gap: bool
    processes: tuple[ProcessSample, ...]
    exited: tuple[ProcessKey, ...]
    logical_cores: int
    cpu_busy_s: float
    memory_available_bytes: int
    cpu_busy_per_core_s: PerCore | None = None
    awake_s: float | None = None  # growth of the clock that stops during suspend
    capped_deltas: int | None = None  # deltas cut to interval_s x logical_cores
    start_unread_processes: int | None = None  # processes left out: no start time, no key
    clock_step: bool | None = None  # the wall clock stepped during this interval
    expected_interval_s: float | None = None  # the cadence the sampler was asked for
    boot_id: str | None = None  # Linux: the boot the processes' start stamps count from


class WorkloadSample(Record):
    """One workload's totals for one interval, ready to store.

    Each figure is the sum over the workload's processes that gave a reading: a full sum when
    all did, a partial sum when only some did, and None (unavailable) when none did (I15). A
    *_missing count is the number of the workload's processes with no reading of that figure,
    so a sum over the rest is partial when it is above 0. source names the path that measured
    the CPU time (I7 (a)); the partial marks are these counts, one per figure.

    memory_bytes is the growth unit; memory_total_unit_bytes the total unit (USS or PSS).
    """

    taken_at: float
    interval_s: float
    workload: str
    source: AccountingSource
    cpu_s: float | None  # None: no process had a CPU reading this interval (I15, I16)
    memory_bytes: int | None
    io_read_bytes: int | None
    io_write_bytes: int | None
    processes: int
    started: int
    gap: bool = False
    awake_s: float | None = None
    memory_total_unit_bytes: int | None = None
    memory_total_unit_age_s: float | None = None  # age of the oldest reading in that sum
    gpu_engine_busy_s: ByEngine | None = None
    io_missing: int | None = None
    memory_missing: int | None = None  # processes with no total-unit reading
    gpu_missing: int | None = None
    cpu_missing: int | None = None  # processes with no CPU reading this interval (I16)


class Bucket(Record):
    """One series over one bucket of time, holding everything needed to merge buckets exactly.

    Counters are sums. Gauges keep minimum, maximum, time-weighted mean and last value.
    The two histograms are time-weighted, so percentiles can be read after merging.
    A sum over samples of which some have no figure keeps the samples that have one; it is None
    when none of them has one. The CPU sum is such a sum, as the I/O sums are. io_missing and
    cpu_missing add up the samples' missing-process counts. The memory gauges cover the samples
    with a growth-unit reading and are None when none has one.
    """

    series: str
    start: float
    width_s: float
    covered_s: float
    samples: int
    active_s: float
    cpu_s: float | None
    io_read_bytes: int | None
    io_write_bytes: int | None
    started: int
    memory_min: int | None
    memory_max: int | None
    memory_mean: float | None
    memory_last: int | None
    processes_max: int
    cores_hist: tuple[float, ...]
    memory_hist: tuple[float, ...]
    logical_cores: int
    capacity_core_s: float
    interval_min_s: float | None
    interval_max_s: float | None
    epoch: int
    awake_s: float | None = None
    memory_total_unit_max: int | None = None
    memory_total_unit_mean: float | None = None
    memory_total_unit_age_s: float | None = None  # age of the oldest reading the bucket used
    gpu_engine_percent_max: ByEngine | None = None
    gpu_engine_percent_mean: ByEngine | None = None
    io_missing: int | None = None  # processes missing an I/O reading, summed over the samples
    cpu_missing: int | None = None  # processes missing a CPU reading, summed over the samples


class Finding(Record):
    """Something a detector noticed, with the evidence that triggered it."""

    kind: str
    severity: Severity
    confidence: Confidence
    workload: str
    window_start: float
    window_end: float
    evidence: tuple[str, ...]


class GroupTotals(Record):
    """What the kernel counted for one tagged group over one interval. The I/O is None when
    the group cannot report it. The peak commit is never current memory and never added to it."""

    cpu_s: float
    io_read_bytes: int | None
    io_write_bytes: int | None
    processes: int
    processes_started: int | None = None
    processes_active: int | None = None
    peak_commit_bytes: int | None = None
