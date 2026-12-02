"""Probe 2, the bulk snapshot and the Rust trigger (P0-W6-T2, gate P0.9, decision B2).

Run it from the repository root, on the owner's Windows machine, as the signed-in user:

    uv run python scripts/probes/bulk_snapshot.py

It takes about 80 minutes. Each provider, the bulk prototype and the psutil provider, drives the
collector's hot path, Sampler, Attributor, aggregate and RawFile, at a fixed 2 s and a fixed 5 s
for 10 minutes each, at the machine's own process count; then again with 150 extra idle
processes the probe starts itself, so that the figure for 300 processes comes from two points
on a straight line. For each run it prints a line per tick and then the figures of gate P0.9:
process count, CPU ms per tick with the probe's user and kernel CPU apart (GetProcessTimes),
cost per process, share of one core, the raw store's share of the tick, and the largest private
bytes of samples taken every 10 s. After the runs: one USS round for the 25 largest processes
and the combined share at the 5 s interval for a uss_interval of 30 s, 60 s and 5 minutes (K2);
Defender's CPU time over the runs, or unavailable (K11); per-field availability for other users'
processes; the 300-process figures; and the trigger of docs/11-language.md:21-24.

The trigger fires if the bulk prototype at 300 processes uses over 60 ms of CPU per tick at
2 s (3% of one core), over 50 ms per tick at 5 s (1%), or over 83,886,080 private bytes. The
psutil figures are reported, not judged (I56). A trigger that fires stops the build before P2.

The bulk prototype calls NtQuerySystemInformation(SystemProcessInformation) and parses the buffer
with structures of fixed-width ctypes types, whose layout tests/test_probe_bulk.py checks against
the documented 64-bit offsets on both systems. pid 0, the Idle process, is left out. Each process
is keyed on its CreateTime integer, and its Snapshot places the stamps on the interval clock as
the psutil provider does on Windows, so the sampler credits a process born in an interval with
that interval's CPU.

The bulk runs come before the psutil runs, so that the private bytes the trigger judges are not
raised by what the psutil provider left in the heap: the bulk prototype at the machine's own
count, then the 150 extra processes start, the bulk prototype and then psutil with them, the
extra processes are told to exit, and psutil at the machine's own count.

It observes only (fixed rule 1): it reads every process and changes none. The extra processes
are its own: each waits on a pipe the probe holds and exits on its own when the probe closes it,
or after a time limit of its own; the probe never terminates a process. It needs no
administrator rights (fixed rule 2) and opens no connection (fixed rule 3). The raw file goes in
a temporary folder, in the default exe_only redaction, and is deleted at the end. It prints no
user name, host name, folder path or process name. Every Windows call is made inside a function,
so the module loads on Linux, where only the psutil provider runs.
"""

from __future__ import annotations

import argparse
import contextlib
import ctypes
import functools
import os
import platform
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Final

import psutil

from submeter.attribution.rules import Attributor, RuleSet, aggregate
from submeter.collector.sampler import Sampler
from submeter.core.models import ProcessCounters, ProcessKey, Snapshot, SystemCounters
from submeter.providers.psutil_provider import FILETIME_PER_S, FILETIME_UNIX_S, PsutilProvider
from submeter.store.raw import RawFile

# --- the plan's values (docs/PLAN.md 6.4, P0.9; docs/11-language.md:21-24) -------------------

RUN_S: Final = 600.0  # 10 minutes per provider, interval and process count
INTERVALS_S: Final = (2.0, 5.0)  # the default active and idle intervals
EXTRA_PROCESSES: Final = 150  # the second point
USS_TOP: Final = 25  # R76: one USS round for the 25 largest processes
USS_ROUNDS: Final = 5  # the round is timed 5 times, as GetProcessTimes counts in clock ticks
USS_INTERVALS_S: Final = (30.0, 60.0, 300.0)  # K2
MEMORY_EVERY_S: Final = 10.0  # private bytes sampled every 10 s
TARGET_PROCESSES: Final = 300
ACTIVE_S: Final = 2.0
IDLE_S: Final = 5.0
CPU_LIMIT_ACTIVE_MS: Final = 60.0  # 3% of one core at 2 s
CPU_LIMIT_IDLE_MS: Final = 50.0  # 1% of one core at 5 s
PRIVATE_LIMIT_BYTES: Final = 83_886_080  # 80 MB, the collector's part of 150 MB (I56)
KEYFRAME_EVERY_S: Final = 600.0  # RawStore's default keyframe interval
TIMEOUT_S: Final = 120.0  # the longest the probe waits for the extra processes to exit
BULK: Final = "bulk"
PSUTIL: Final = "psutil"
DEFENDER: Final = "msmpeng.exe"
RULES: Final = Path(__file__).resolve().parents[2] / "examples" / "rules.toml"
NOT_ON_WINDOWS: Final = "NtQuerySystemInformation exists only on Windows"
MEMORY_NAME: Final = "private bytes" if sys.platform == "win32" else "resident bytes"

# --- NtQuerySystemInformation(SystemProcessInformation) ----------------------------------------

SYSTEM_PROCESS_INFORMATION_CLASS: Final = 5
STATUS_SUCCESS: Final = 0
STATUS_INFO_LENGTH_MISMATCH: Final = 0xC000_0004
FIRST_BUFFER_BYTES: Final = 1 << 20
BUFFER_SLACK_BYTES: Final = 64 * 1024  # processes start between the size query and the read


class UNICODE_STRING(ctypes.Structure):
    """16 bytes on x64: Length and MaximumLength in bytes, then the UTF-16 text's address."""

    _fields_ = [
        ("Length", ctypes.c_uint16),
        ("MaximumLength", ctypes.c_uint16),
        ("Buffer", ctypes.c_uint64),  # PWSTR, at offset 8 after 4 bytes of padding
    ]


class SYSTEM_PROCESS_INFORMATION(ctypes.Structure):
    """One entry of the buffer on 64-bit Windows, 256 bytes; its threads and name follow it.

    winternl.h names the fields from WorkingSetPrivateSize to KernelTime Reserved1[48], and the
    I/O counts Reserved7[6]; the names here are psutil's and phnt's. Every width is fixed, so
    the layout is the same on Linux, where the tests check it.
    """

    _fields_ = [
        ("NextEntryOffset", ctypes.c_uint32),
        ("NumberOfThreads", ctypes.c_uint32),
        ("WorkingSetPrivateSize", ctypes.c_uint64),
        ("HardFaultCount", ctypes.c_uint32),
        ("NumberOfThreadsHighWatermark", ctypes.c_uint32),
        ("CycleTime", ctypes.c_uint64),
        ("CreateTime", ctypes.c_uint64),  # FILETIME: 100 ns units since 1601, UTC
        ("UserTime", ctypes.c_uint64),  # 100 ns units
        ("KernelTime", ctypes.c_uint64),
        ("ImageName", UNICODE_STRING),
        ("BasePriority", ctypes.c_int32),
        ("UniqueProcessId", ctypes.c_uint64),
        ("InheritedFromUniqueProcessId", ctypes.c_uint64),
        ("HandleCount", ctypes.c_uint32),
        ("SessionId", ctypes.c_uint32),
        ("UniqueProcessKey", ctypes.c_uint64),
        ("PeakVirtualSize", ctypes.c_uint64),
        ("VirtualSize", ctypes.c_uint64),
        ("PageFaultCount", ctypes.c_uint32),
        ("PeakWorkingSetSize", ctypes.c_uint64),
        ("WorkingSetSize", ctypes.c_uint64),
        ("QuotaPeakPagedPoolUsage", ctypes.c_uint64),
        ("QuotaPagedPoolUsage", ctypes.c_uint64),
        ("QuotaPeakNonPagedPoolUsage", ctypes.c_uint64),
        ("QuotaNonPagedPoolUsage", ctypes.c_uint64),
        ("PagefileUsage", ctypes.c_uint64),  # private bytes, as psutil's vms on Windows
        ("PeakPagefileUsage", ctypes.c_uint64),
        ("PrivatePageCount", ctypes.c_uint64),
        ("ReadOperationCount", ctypes.c_uint64),
        ("WriteOperationCount", ctypes.c_uint64),
        ("OtherOperationCount", ctypes.c_uint64),
        ("ReadTransferCount", ctypes.c_uint64),
        ("WriteTransferCount", ctypes.c_uint64),
        ("OtherTransferCount", ctypes.c_uint64),
    ]


@dataclass(frozen=True, slots=True)
class Entry:
    """One process as the buffer holds it. Times are 100 ns integers, as the kernel gives them."""

    pid: int
    parent_pid: int
    name: str
    threads: int
    handles: int
    session_id: int
    create_time: int
    user_time: int
    kernel_time: int
    private_bytes: int
    working_set_bytes: int
    read_bytes: int
    write_bytes: int


def _image_name(view: memoryview, name: UNICODE_STRING, base_address: int) -> str:
    """The UTF-16-LE text at the name's address, which lies inside the same buffer."""
    if name.Length == 0 or name.Buffer == 0:
        return ""
    start = name.Buffer - base_address
    if start < 0 or start + name.Length > len(view):
        raise ValueError(f"an image name points outside the buffer, at offset {start}")
    return bytes(view[start : start + name.Length]).decode("utf-16-le", "replace")


def parse(buffer: Any, base_address: int) -> list[Entry]:
    """Every process in a SystemProcessInformation buffer, chained by NextEntryOffset.

    base_address is where the buffer starts in memory: the names are addresses, as the kernel
    wrote them. pid 0, the Idle process, whose CPU time is the machine's idle time, is left out.
    """
    view = memoryview(buffer).cast("B")
    header = ctypes.sizeof(SYSTEM_PROCESS_INFORMATION)
    entries: list[Entry] = []
    offset = 0
    while True:
        if offset + header > len(view):
            raise ValueError(
                f"an entry at offset {offset} runs past the buffer's {len(view)} bytes"
            )
        info = SYSTEM_PROCESS_INFORMATION.from_buffer_copy(view, offset)
        if info.UniqueProcessId != 0:
            name = _image_name(view, info.ImageName, base_address)
            if not name and info.UniqueProcessId == 4:
                name = "System"
            entries.append(
                Entry(
                    pid=info.UniqueProcessId,
                    parent_pid=info.InheritedFromUniqueProcessId,
                    name=name,
                    threads=info.NumberOfThreads,
                    handles=info.HandleCount,
                    session_id=info.SessionId,
                    create_time=info.CreateTime,
                    user_time=info.UserTime,
                    kernel_time=info.KernelTime,
                    private_bytes=info.PagefileUsage,
                    working_set_bytes=info.WorkingSetSize,
                    read_bytes=info.ReadTransferCount,
                    write_bytes=info.WriteTransferCount,
                )
            )
        if info.NextEntryOffset == 0:
            return entries
        offset += info.NextEntryOffset


def to_snapshot(
    entries: Sequence[Entry],
    *,
    taken_at: float,
    monotonic: float,
    system: SystemCounters,
    awake: float | None = None,
) -> Snapshot:
    """The prototype's Snapshot: cumulative counters, keyed on pid and the CreateTime integer.

    CreateTime is wall-clock time, so stamp 0, 1601-01-01 UTC, falls on the interval clock at
    monotonic - (taken_at + FILETIME_UNIX_S), as the psutil provider places it on Windows.
    """
    processes = tuple(
        ProcessCounters(
            key=ProcessKey(pid=entry.pid, started=entry.create_time),
            parent_pid=entry.parent_pid,
            exe=entry.name,
            name=entry.name,
            cpu_s=(entry.user_time + entry.kernel_time) / FILETIME_PER_S,
            io_read_bytes=entry.read_bytes,
            io_write_bytes=entry.write_bytes,
            memory_bytes=entry.private_bytes,
            threads=entry.threads,
            handles=entry.handles,
        )
        for entry in entries
    )
    return Snapshot(
        taken_at=taken_at,
        monotonic=monotonic,
        awake=awake,
        processes=processes,
        system=system,
        start_unread_processes=0,  # the buffer holds every process's CreateTime
        started_per_s=FILETIME_PER_S,
        started_origin_s=monotonic - (taken_at + FILETIME_UNIX_S),
    )


# --- Windows calls -----------------------------------------------------------------------------


class PROCESS_MEMORY_COUNTERS_EX(ctypes.Structure):
    _fields_ = [
        ("cb", ctypes.c_uint32),
        ("PageFaultCount", ctypes.c_uint32),
        ("PeakWorkingSetSize", ctypes.c_size_t),
        ("WorkingSetSize", ctypes.c_size_t),
        ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
        ("QuotaPagedPoolUsage", ctypes.c_size_t),
        ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
        ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
        ("PagefileUsage", ctypes.c_size_t),
        ("PeakPagefileUsage", ctypes.c_size_t),
        ("PrivateUsage", ctypes.c_size_t),
    ]


@functools.cache
def _ntdll() -> Any:
    ntdll = ctypes.WinDLL("ntdll")
    ntdll.NtQuerySystemInformation.restype = ctypes.c_uint32  # NTSTATUS, compared unsigned
    ntdll.NtQuerySystemInformation.argtypes = (
        ctypes.c_int,
        ctypes.c_void_p,
        ctypes.c_uint32,
        ctypes.POINTER(ctypes.c_uint32),
    )
    return ntdll


@functools.cache
def _kernel32() -> Any:
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.GetCurrentProcess.restype = ctypes.c_void_p
    kernel32.GetCurrentProcess.argtypes = ()
    kernel32.GetProcessTimes.restype = ctypes.c_int
    kernel32.GetProcessTimes.argtypes = (ctypes.c_void_p, *[ctypes.POINTER(ctypes.c_uint64)] * 4)
    kernel32.K32GetProcessMemoryInfo.restype = ctypes.c_int
    kernel32.K32GetProcessMemoryInfo.argtypes = (
        ctypes.c_void_p,
        ctypes.POINTER(PROCESS_MEMORY_COUNTERS_EX),
        ctypes.c_uint32,
    )
    kernel32.QueryUnbiasedInterruptTime.restype = ctypes.c_int
    kernel32.QueryUnbiasedInterruptTime.argtypes = (ctypes.POINTER(ctypes.c_uint64),)
    return kernel32


def _failed(call: str) -> OSError:
    return OSError(f"{call} failed with error {ctypes.get_last_error()}")


def clocks() -> tuple[float, float | None]:
    """The interval clock, which counts suspend, and the clock that stops during it, if read."""
    if sys.platform == "linux":
        return time.clock_gettime(time.CLOCK_BOOTTIME), time.clock_gettime(time.CLOCK_MONOTONIC)
    if sys.platform == "win32":
        awake = ctypes.c_uint64()  # 100 ns units
        _kernel32().QueryUnbiasedInterruptTime(ctypes.byref(awake))
        return time.monotonic(), awake.value / 1e7
    return time.monotonic(), None


def own_cpu() -> tuple[float, float]:
    """The probe's own user and kernel CPU seconds: GetProcessTimes on Windows."""
    if sys.platform == "win32":
        kernel32 = _kernel32()
        created, exited, kernel, user = (ctypes.c_uint64() for _ in range(4))
        if not kernel32.GetProcessTimes(
            kernel32.GetCurrentProcess(),
            ctypes.byref(created),
            ctypes.byref(exited),
            ctypes.byref(kernel),
            ctypes.byref(user),
        ):
            raise _failed("GetProcessTimes")
        return user.value / FILETIME_PER_S, kernel.value / FILETIME_PER_S
    times = os.times()
    return times.user, times.system


def own_private_bytes() -> int:
    """The probe's private bytes (GetProcessMemoryInfo); its resident bytes off Windows."""
    if sys.platform == "win32":
        kernel32 = _kernel32()
        counters = PROCESS_MEMORY_COUNTERS_EX()
        counters.cb = ctypes.sizeof(counters)
        if not kernel32.K32GetProcessMemoryInfo(
            kernel32.GetCurrentProcess(), ctypes.byref(counters), counters.cb
        ):
            raise _failed("GetProcessMemoryInfo")
        return int(counters.PrivateUsage)
    return int(psutil.Process().memory_info().rss)


def elevated() -> bool | None:
    """True when the probe runs with administrator rights, which its evidence must not have."""
    try:
        if sys.platform == "win32":
            return bool(ctypes.windll.shell32.IsUserAnAdmin())
        return os.geteuid() == 0
    except (AttributeError, OSError):
        return None


def system_counters() -> SystemCounters:
    """The machine's counters, read as the psutil provider reads them."""
    per_core = psutil.cpu_times(percpu=True)
    busy = tuple(
        sum(t)
        - t.idle
        - getattr(t, "iowait", 0.0)
        - getattr(t, "guest", 0.0)
        - getattr(t, "guest_nice", 0.0)
        for t in per_core
    )
    memory = psutil.virtual_memory()
    return SystemCounters(
        logical_cores=len(per_core),
        cpu_busy_s=busy,
        memory_total_bytes=memory.total,
        memory_available_bytes=memory.available,
    )


class BulkProvider:
    """The prototype: one NtQuerySystemInformation call reads every process. Windows only."""

    name = "process.bulk (prototype)"

    def __init__(self) -> None:
        if sys.platform != "win32":
            raise OSError(NOT_ON_WINDOWS)
        self._buffer = ctypes.create_string_buffer(FIRST_BUFFER_BYTES)

    def read(self) -> list[Entry]:
        while True:
            needed = ctypes.c_uint32()
            status = _ntdll().NtQuerySystemInformation(
                SYSTEM_PROCESS_INFORMATION_CLASS,
                self._buffer,
                len(self._buffer),
                ctypes.byref(needed),
            )
            if status == STATUS_INFO_LENGTH_MISMATCH:
                size = max(needed.value, len(self._buffer)) + BUFFER_SLACK_BYTES
                self._buffer = ctypes.create_string_buffer(size)
                continue
            if status != STATUS_SUCCESS:
                raise OSError(f"NtQuerySystemInformation failed with NTSTATUS 0x{status:08X}")
            return parse(self._buffer, ctypes.addressof(self._buffer))

    def snapshot(self) -> Snapshot:
        taken_at, (monotonic, awake) = time.time(), clocks()
        entries = self.read()
        return to_snapshot(
            entries, taken_at=taken_at, monotonic=monotonic, system=system_counters(), awake=awake
        )


# --- the figures -------------------------------------------------------------------------------


def at_count(first: tuple[float, float], second: tuple[float, float], count: float) -> float:
    """The figure at `count` processes on the straight line through two (count, figure) points."""
    (n1, y1), (n2, y2) = first, second
    if n1 == n2:
        raise ValueError("the two points have the same process count")
    return y1 + (y2 - y1) * (count - n1) / (n2 - n1)


@dataclass(frozen=True)
class Breach:
    limit: str  # cpu_at_2s, cpu_at_5s or private_bytes
    value: float
    threshold: float
    text: str


@dataclass(frozen=True)
class Decision:
    fires: bool
    breaches: tuple[Breach, ...]
    cpu_active_ms: float
    cpu_idle_ms: float
    private_bytes: float


def trigger(cpu_active_ms: float, cpu_idle_ms: float, private_bytes: float) -> Decision:
    """docs/11-language.md:21-24, for the bulk prototype at 300 processes: each limit fires
    only when the figure is over it."""
    limits = (
        (
            "cpu_at_2s",
            cpu_active_ms,
            CPU_LIMIT_ACTIVE_MS,
            f"{cpu_active_ms:.1f} ms of CPU per tick at 2 s, over 60 ms (3% of one core)",
        ),
        (
            "cpu_at_5s",
            cpu_idle_ms,
            CPU_LIMIT_IDLE_MS,
            f"{cpu_idle_ms:.1f} ms of CPU per tick at 5 s, over 50 ms (1% of one core)",
        ),
        (
            "private_bytes",
            private_bytes,
            PRIVATE_LIMIT_BYTES,
            f"{private_bytes:,.0f} private bytes, over 83,886,080 (80 MB)",
        ),
    )
    breaches = tuple(
        Breach(limit, value, threshold, text)
        for limit, value, threshold, text in limits
        if value > threshold
    )
    return Decision(bool(breaches), breaches, cpu_active_ms, cpu_idle_ms, private_bytes)


def describe_trigger(decision: Decision) -> str:
    if decision.fires:
        return "trigger: fires: " + "; ".join(breach.text for breach in decision.breaches)
    return (
        f"trigger: does not fire: {decision.cpu_active_ms:.1f} ms per tick at 2 s (limit 60 ms), "
        f"{decision.cpu_idle_ms:.1f} ms per tick at 5 s (limit 50 ms), "
        f"{decision.private_bytes:,.0f} private bytes (limit 83,886,080)"
    )


# --- one run -----------------------------------------------------------------------------------

PARTS: Final = ("snapshot", "sampler", "attribution", "store")


@dataclass
class Tick:
    number: int
    processes: int
    wall_ms: dict[str, float]
    cpu_ms: dict[str, float]  # this thread's CPU, counted in clock ticks on Windows
    rows: int
    workloads: int

    def line(self) -> str:
        parts = ", ".join(f"{part} {self.wall_ms[part]:.1f}" for part in PARTS)
        return (
            f"tick {self.number}: {self.processes} processes, "
            f"{sum(self.wall_ms.values()):.1f} ms wall ({parts}), "
            f"{sum(self.cpu_ms.values()):.1f} ms thread CPU, "
            f"{self.workloads} workloads, {self.rows} process rows"
        )


@dataclass
class Run:
    number: int
    provider: str
    interval_s: float
    point: str  # "own" or "extra"
    ticks: list[Tick] = field(default_factory=list)
    user_s: float = 0.0
    kernel_s: float = 0.0
    elapsed_s: float = 0.0
    private_samples: list[int] = field(default_factory=list)
    overran: int = 0
    defender_s: float | None = None
    defender_note: str = ""

    @property
    def processes(self) -> float:
        return statistics.fmean(t.processes for t in self.ticks)

    @property
    def cpu_ms(self) -> float:
        return (self.user_s + self.kernel_s) * 1000.0 / len(self.ticks)

    @property
    def per_process_ms(self) -> float:
        return self.cpu_ms / self.processes

    @property
    def core_share(self) -> float:
        return self.cpu_ms / (self.interval_s * 1000.0)

    @property
    def private_max(self) -> int:
        return max(self.private_samples)

    def store_share(self, kind: str) -> float | None:
        ticks = [t.wall_ms if kind == "wall" else t.cpu_ms for t in self.ticks]
        whole = sum(sum(t.values()) for t in ticks)
        return sum(t["store"] for t in ticks) / whole if whole > 0 else None

    def summary(self) -> str:
        wall, cpu = self.store_share("wall"), self.store_share("cpu")
        cpu_share = "unavailable (no thread CPU counted)" if cpu is None else f"{cpu:.1%}"
        wall_share = "unavailable" if wall is None else f"{wall:.1%}"
        defender = f"{self.defender_s:.3f} s" if self.defender_s is not None else self.defender_note
        return (
            f"summary: {len(self.ticks)} ticks in {self.elapsed_s:.1f} s, "
            f"{self.processes:.1f} processes on average; CPU {self.cpu_ms:.2f} ms per tick "
            f"(user {self.user_s * 1000 / len(self.ticks):.2f}, "
            f"kernel {self.kernel_s * 1000 / len(self.ticks):.2f}), "
            f"{self.per_process_ms:.4f} ms per process, {self.core_share:.2%} of one core; "
            f"raw store {wall_share} of the tick's wall time, {cpu_share} of its thread CPU; "
            f"largest {MEMORY_NAME} {self.private_max:,} ({len(self.private_samples)} samples, "
            f"every {MEMORY_EVERY_S:.0f} s); Defender CPU {defender}; "
            f"{self.overran} ticks overran the interval"
        )


def _remove(path: Path) -> None:
    for leftover in (path, path.with_name(path.name + "-wal"), path.with_name(path.name + "-shm")):
        leftover.unlink(missing_ok=True)


def run(
    run_: Run,
    snapshot: Callable[[], Snapshot],
    ticks: int,
    folder: Path,
    rules: RuleSet,
    defender: Callable[[], float | None] | None = None,
) -> Run:
    """Drive Sampler, Attributor, aggregate and RawFile for `ticks` ticks at a fixed interval.

    A baseline snapshot comes first and is not timed, because the sampler's first call gives no
    batch. The run's CPU is the probe's own over the timed ticks and the waits between them.
    """
    sampler = Sampler()
    attributor = Attributor(rules, self_pids={os.getpid()})
    path = folder / f"run-{run_.number}.db"
    raw = RawFile(path)  # exe_only redaction, the default
    last_at: float | None = None
    keyframe_at: float | None = None
    defender_before = defender() if defender is not None else None
    try:
        sampler.ingest(snapshot())
        run_.private_samples.append(own_private_bytes())
        user0, kernel0 = own_cpu()
        start = time.monotonic()
        next_memory = start + MEMORY_EVERY_S
        for number in range(1, ticks + 1):
            wait = start + number * run_.interval_s - time.monotonic()
            if wait > 0:
                time.sleep(wait)
            else:
                run_.overran += 1
            wall: dict[str, float] = {}
            cpu: dict[str, float] = {}
            w0, c0 = time.perf_counter(), time.thread_time()
            taken = snapshot()
            w1, c1 = time.perf_counter(), time.thread_time()
            batch = sampler.ingest(taken)
            if batch is None:
                raise RuntimeError("the sampler gave no batch after its baseline")
            w2, c2 = time.perf_counter(), time.thread_time()
            assignment = attributor.assign(batch.processes, exited=batch.exited)
            workloads = aggregate(batch, assignment)
            w3, c3 = time.perf_counter(), time.thread_time()
            keyframe = keyframe_at is None or batch.taken_at - keyframe_at >= KEYFRAME_EVERY_S
            if keyframe:
                keyframe_at = batch.taken_at
            workload_of = {key: found.workload for key, found in assignment.items()}
            rows = raw.write(batch, workloads, workload_of, keyframe=keyframe)
            w4, c4 = time.perf_counter(), time.thread_time()
            last_at = batch.taken_at
            for part, (wa, wb, ca, cb) in zip(
                PARTS,
                ((w0, w1, c0, c1), (w1, w2, c1, c2), (w2, w3, c2, c3), (w3, w4, c3, c4)),
                strict=True,
            ):
                wall[part], cpu[part] = (wb - wa) * 1000.0, (cb - ca) * 1000.0
            run_.ticks.append(Tick(number, len(taken.processes), wall, cpu, rows, len(workloads)))
            if time.monotonic() >= next_memory:
                run_.private_samples.append(own_private_bytes())
                next_memory += MEMORY_EVERY_S
        user1, kernel1 = own_cpu()
        run_.elapsed_s = time.monotonic() - start
        run_.user_s, run_.kernel_s = user1 - user0, kernel1 - kernel0
        run_.private_samples.append(own_private_bytes())
    finally:
        raw.close(last_at)
        _remove(path)
    if defender is None:
        run_.defender_note = "unavailable"
    else:
        after = defender()
        if defender_before is not None and after is not None and after >= defender_before:
            run_.defender_s = after - defender_before
        else:
            run_.defender_note = "unavailable (not readable, or Defender restarted)"
    return run_


# --- the extra idle processes ------------------------------------------------------------------

# Each waits on its standard input, a pipe the probe holds, and exits when the probe closes it
# (or exits itself); a timer of its own ends it after the limit given, if the pipe never closes.
IDLE_CHILD: Final = (
    "import os, sys, threading; "
    "t = threading.Timer(float(sys.argv[1]), os._exit, (0,)); t.daemon = True; t.start(); "
    "sys.stdin.buffer.read(); os._exit(0)"
)


def start_idle(count: int, limit_s: float) -> list[subprocess.Popen[bytes]]:
    """Start `count` idle processes of the base interpreter, never a virtual environment's
    redirector, which would start a second process for each (docs/PLAN.md 7.4)."""
    python = getattr(sys, "_base_executable", None) or sys.executable
    children: list[subprocess.Popen[bytes]] = []
    for _ in range(count):
        children.append(
            subprocess.Popen(
                [python, "-I", "-S", "-c", IDLE_CHILD, f"{limit_s:.0f}"],
                stdin=subprocess.PIPE,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        )
    time.sleep(0.5 + 0.02 * count)  # let them finish starting before the runs measure
    return children


def release_idle(children: Sequence[subprocess.Popen[bytes]], timeout_s: float) -> str:
    """Close each pipe, the signal to exit, and wait for them. A process is never terminated."""
    for child in children:
        if child.stdin is not None:
            with contextlib.suppress(OSError):
                child.stdin.close()
    deadline = time.monotonic() + timeout_s
    exited = 0
    for child in children:
        try:
            child.wait(timeout=max(0.0, deadline - time.monotonic()))
            exited += 1
        except subprocess.TimeoutExpired:
            pass
    text = f"extra processes: {len(children)} started, {exited} exited on their own"
    if exited < len(children):
        text += (
            f"; {len(children) - exited} still running after {timeout_s:.0f} s, left to exit "
            "on their own time limit"
        )
    return text


# --- after the runs ----------------------------------------------------------------------------


def defender_reader(bulk: BulkProvider | None) -> tuple[Callable[[], float | None] | None, str]:
    """A reader of Defender's (MsMpEng.exe) CPU seconds, or None and the reason it is unavailable.

    The bulk call gives every process's CPU time to a standard user, a protected one included;
    psutil is tried only where the bulk call is not made.
    """
    if sys.platform != "win32":
        return None, "unavailable: Defender runs only on Windows"

    def read() -> float | None:
        if bulk is not None:
            found = [e for e in bulk.read() if e.name.lower() == DEFENDER]
            if not found:
                return None
            return sum(e.user_time + e.kernel_time for e in found) / FILETIME_PER_S
        total: float | None = None
        for process in psutil.process_iter(["name"]):
            if str(process.info.get("name") or "").lower() != DEFENDER:
                continue
            try:
                times = process.cpu_times()
            except psutil.Error:
                return None
            total = (total or 0.0) + times.user + times.system
        return total

    if read() is None:
        return None, "unavailable: MsMpEng.exe is not running, or its CPU time is refused"
    how = "the bulk snapshot" if bulk is not None else "psutil"
    return read, f"read through {how}"


def uss_round(snapshot: Snapshot, top: int, rounds: int) -> tuple[str, float | None]:
    """Time reading USS for the `top` largest processes by private bytes, `rounds` times.

    Returns the description and the mean CPU ms of one round, or None if none was timed.
    """
    largest = sorted(snapshot.processes, key=lambda p: p.memory_bytes, reverse=True)[:top]
    read = refused = gone = 0
    cpu_ms: list[float] = []
    wall_ms: list[float] = []
    for _ in range(rounds):
        read = refused = gone = 0
        user0, kernel0 = own_cpu()
        w0 = time.perf_counter()
        for process in largest:
            try:
                psutil.Process(process.key.pid).memory_full_info()
                read += 1
            except psutil.NoSuchProcess:
                gone += 1
            except psutil.Error:
                refused += 1
        wall_ms.append((time.perf_counter() - w0) * 1000.0)
        user1, kernel1 = own_cpu()
        cpu_ms.append((user1 - user0 + kernel1 - kernel0) * 1000.0)
    if not cpu_ms:
        return "USS round: not timed (no rounds asked for)", None
    mean = statistics.fmean(cpu_ms)
    return (
        f"USS round, the {len(largest)} largest processes by private bytes: {read} read, "
        f"{refused} refused, {gone} gone; {mean:.2f} ms CPU and "
        f"{statistics.fmean(wall_ms):.2f} ms wall per round, the mean of {rounds} rounds "
        f"(CPU per round: {', '.join(f'{ms:.1f}' for ms in cpu_ms)})",
        mean,
    )


def own_pids() -> set[int]:
    """The pids whose owner reads as this user. Another user's owner is refused to a standard
    user on Windows, so "other" means another user's or unreadable."""
    me = psutil.Process().username()
    mine: set[int] = set()
    for process in psutil.process_iter():
        try:
            if process.username() == me:
                mine.add(process.pid)
        except psutil.Error:
            pass
    return mine


def availability(name: str, snapshot: Snapshot, mine: set[int]) -> list[str]:
    """How many of the processes each field was read for, other users' and the user's own."""
    lines = []
    for label, chosen in (
        (
            "other users' (or unreadable owner)",
            [p for p in snapshot.processes if p.key.pid not in mine],
        ),
        ("this user's", [p for p in snapshot.processes if p.key.pid in mine]),
    ):
        counts = {
            "CPU": sum(p.cpu_s is not None for p in chosen),
            "I/O": sum(
                p.io_read_bytes is not None and p.io_write_bytes is not None for p in chosen
            ),
            "memory above 0": sum(p.memory_bytes > 0 for p in chosen),
            "threads": sum(p.threads is not None for p in chosen),
            "handles": sum(p.handles is not None for p in chosen),
            "command line": sum(p.cmdline is not None for p in chosen),
            "parent": sum(p.parent_pid is not None for p in chosen),
            "fully readable": sum(not p.restricted for p in chosen),
        }
        fields = ", ".join(f"{field} {count}" for field, count in counts.items())
        lines.append(f"  {name}, {label} processes: {len(chosen)}; {fields}")
    unread = snapshot.start_unread_processes
    lines.append(
        f"  {name}: {'unavailable' if unread is None else unread} more processes without a "
        "readable start time, not keyed and not in the counts above"
    )
    return lines


# --- the report --------------------------------------------------------------------------------


def _figure(runs: Sequence[Run], provider: str, interval_s: float) -> dict[str, Run]:
    return {r.point: r for r in runs if r.provider == provider and r.interval_s == interval_s}


def at_300(runs: Sequence[Run], provider: str, interval_s: float, value: str) -> float | None:
    """A run figure at 300 processes from the two points, or None with one point."""
    points = _figure(runs, provider, interval_s)
    if set(points) != {"own", "extra"}:
        return None
    own, extra = points["own"], points["extra"]
    try:
        return at_count(
            (own.processes, float(getattr(own, value))),
            (extra.processes, float(getattr(extra, value))),
            TARGET_PROCESSES,
        )
    except ValueError:
        return None


def _parse_args(argv: Sequence[str] | None) -> argparse.Namespace:
    def positive(text: str) -> float:
        value = float(text)
        if not 0 < value <= 86_400:
            raise argparse.ArgumentTypeError(f"{text} is outside 0 < seconds <= 86400")
        return value

    def count(limit: int) -> Callable[[str], int]:
        def check(text: str) -> int:
            value = int(text)
            if not 0 <= value <= limit:
                raise argparse.ArgumentTypeError(f"{text} is outside 0 to {limit}")
            return value

        return check

    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0] if __doc__ else None)
    parser.add_argument("--providers", nargs="+", choices=(BULK, PSUTIL), default=[BULK, PSUTIL])
    parser.add_argument("--run-s", type=positive, default=RUN_S, help="seconds per run")
    parser.add_argument("--intervals", nargs="+", type=positive, default=list(INTERVALS_S))
    parser.add_argument("--extra", type=count(1000), default=EXTRA_PROCESSES)
    parser.add_argument("--uss-top", type=count(1000), default=USS_TOP)
    parser.add_argument("--uss-rounds", type=count(100), default=USS_ROUNDS)
    parser.add_argument("--timeout-s", type=positive, default=TIMEOUT_S)
    parser.add_argument(
        "--folder", type=Path, default=None, help="for the raw files; a temporary one if absent"
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = _parse_args(argv)
    say = functools.partial(print, flush=True)
    say("Probe 2: the bulk snapshot and the Rust trigger (P0-W6-T2, gate P0.9, decision B2)")
    providers = [p for p in (BULK, PSUTIL) if p in args.providers]  # the bulk runs come first
    if BULK in providers and sys.platform != "win32":
        say(f"bulk prototype: skipped: {NOT_ON_WINDOWS}")
        providers.remove(BULK)
    if not providers:
        say("no provider to run")
        return 2
    intervals: list[float] = list(dict.fromkeys(args.intervals))
    per_interval = {i: max(1, round(args.run_s / i)) for i in intervals}
    points = ["own", "extra"] if args.extra else ["own"]
    plan: list[tuple[str, str]] = []  # (provider, point), in the order run
    if args.extra and len(providers) == 2:
        plan = [(providers[0], "own"), (providers[0], "extra"), (providers[1], "extra")]
        plan.append((providers[1], "own"))
    else:
        plan = [(provider, point) for point in points for provider in providers]
    total_s = len(plan) * sum(per_interval[i] * i for i in intervals)
    rules = RuleSet.load(RULES) if RULES.is_file() else RuleSet()
    admin = elevated()

    say(f"started {datetime.now(UTC):%Y-%m-%d %H:%M} UTC; about {total_s / 60:.1f} minutes of runs")
    if sys.platform != "win32":
        say(f"memory: {MEMORY_NAME} stands in for private bytes, which only Windows reports")
    say(
        f"system: {platform.platform()}, {platform.machine()}, Python "
        f"{platform.python_version()}, {psutil.cpu_count()} logical cores"
    )
    if admin is None:
        say("running as: unknown (the administrator check failed)")
    elif admin:
        say("running as: an administrator; this run is NOT evidence for a standard user")
    else:
        say("running as: a standard user")
    say(f"rules: {'examples/rules.toml' if RULES.is_file() else 'none'} ({len(rules.rule)} rules)")
    say(
        f"plan: {', '.join(f'{p} at {pt}' for p, pt in plan)}; each at "
        f"{', '.join(f'{i:g} s' for i in intervals)}, {args.run_s:g} s per run "
        f"({', '.join(f'{per_interval[i]} ticks at {i:g} s' for i in intervals)}); "
        f"'own' is the machine's own process count, 'extra' adds {args.extra} idle processes"
    )

    made = args.folder is None
    folder: Path = Path(tempfile.mkdtemp(prefix="submeter-bulk-probe-")) if made else args.folder
    folder.mkdir(parents=True, exist_ok=True)
    bulk = BulkProvider() if sys.platform == "win32" else None
    psutil_provider = PsutilProvider()
    sources: dict[str, Callable[[], Snapshot]] = {PSUTIL: psutil_provider.snapshot}
    if bulk is not None:
        sources[BULK] = bulk.snapshot
    defender, defender_how = defender_reader(bulk)
    say(f"Defender CPU: {defender_how}")

    runs: list[Run] = []
    children: list[subprocess.Popen[bytes]] = []
    released = "extra processes: none started"
    try:
        for provider, point in plan:
            if point == "extra" and not children:
                limit = total_s + args.timeout_s + 600.0
                children = start_idle(args.extra, limit)
                say(f"extra processes: {len(children)} started, each exits by {limit:.0f} s")
            if point == "own" and children:
                released = release_idle(children, args.timeout_s)
                children = []
                say(released)
            for interval in intervals:
                number = len(runs) + 1
                label = "the machine's own count" if point == "own" else f"{args.extra} extra"
                say(f"run {number}: {provider}, every {interval:g} s, {label}")
                done = run(
                    Run(number, provider, interval, point),
                    sources[provider],
                    per_interval[interval],
                    folder,
                    rules,
                    defender,
                )
                for tick in done.ticks:
                    say(tick.line())
                say(done.summary())
                runs.append(done)
        if children:
            released = release_idle(children, args.timeout_s)
            children = []
            say(released)
    finally:
        if children:
            release_idle(children, args.timeout_s)
        if made:
            shutil.rmtree(folder, ignore_errors=True)

    say("")
    say("== results (gate P0.9) ==")
    say(
        "provider  interval  point   processes  CPU ms/tick  user ms  kernel ms  ms/process  "
        f"core share  store (wall)  largest {MEMORY_NAME}"
    )
    for r in runs:
        n = len(r.ticks)
        store = r.store_share("wall")
        say(
            f"{r.provider:<8}  {r.interval_s:>6g} s  {r.point:<6}  {r.processes:>9.1f}  "
            f"{r.cpu_ms:>11.2f}  {r.user_s * 1000 / n:>7.2f}  {r.kernel_s * 1000 / n:>9.2f}  "
            f"{r.per_process_ms:>10.4f}  {r.core_share:>10.2%}  "
            f"{'n/a' if store is None else f'{store:.1%}':>12}  {r.private_max:>17,}"
        )

    say("")
    say(f"== {TARGET_PROCESSES} processes, on the straight line through the two points ==")
    for provider in providers:
        for interval in intervals:
            cpu = at_300(runs, provider, interval, "cpu_ms")
            private = at_300(runs, provider, interval, "private_max")
            if cpu is None or private is None:
                say(f"{provider} at {interval:g} s: unavailable (two points are needed)")
                continue
            pair = _figure(runs, provider, interval)
            low, high = sorted((pair["own"].processes, pair["extra"].processes))
            how = "between" if low <= TARGET_PROCESSES <= high else "extrapolated from"
            say(
                f"{provider} at {interval:g} s: {cpu:.2f} ms CPU per tick, "
                f"{cpu / (interval * 1000):.2%} of one core, {private:,.0f} {MEMORY_NAME} "
                f"({how} the points at {low:.1f} and {high:.1f} processes)"
            )

    say("")
    say("== USS round and the combined share (K2) ==")
    last = sources[providers[0]]()
    text, uss_ms = uss_round(last, args.uss_top, args.uss_rounds)
    say(text)
    idle = IDLE_S if IDLE_S in intervals else max(intervals)
    if idle != IDLE_S:
        say(f"(no 5 s run: the {idle:g} s run stands in for it; a smoke run, not evidence)")
    for provider in providers:
        figures = _figure(runs, provider, idle)
        cases: list[tuple[str, float | None]] = [
            (f"{point} count", figures[point].cpu_ms) for point in figures
        ]
        cases.append((f"{TARGET_PROCESSES} processes", at_300(runs, provider, idle, "cpu_ms")))
        for label, tick_ms in cases:
            if tick_ms is None or uss_ms is None:
                say(f"{provider}, {label}, at {idle:g} s: unavailable")
                continue
            shares = ", ".join(
                f"uss_interval {u:g} s: {tick_ms / (idle * 1000) + uss_ms / (u * 1000):.2%}"
                for u in USS_INTERVALS_S
            )
            say(f"{provider}, {label}, at {idle:g} s, tick and USS round: {shares} of one core")

    say("")
    say("== Defender's CPU time over the runs (K11) ==")
    measured = [r for r in runs if r.defender_s is not None]
    if defender is None or not measured:
        say(f"Defender CPU: {defender_how if defender is None else 'unavailable'}")
    else:
        seconds = sum(r.elapsed_s for r in measured)
        used = sum(r.defender_s or 0.0 for r in measured)
        say(
            f"Defender CPU: {used:.3f} s over {seconds:.0f} s of {len(measured)} runs, "
            f"{used / seconds:.3%} of one core; not compared with a quiet period here"
        )

    say("")
    say("== per-field availability, as a standard user reads it ==")
    if BULK in providers:
        say("  (the bulk prototype reads no command line: the buffer holds none)")
    mine = own_pids()
    for provider in providers:
        for line in availability(provider, sources[provider](), mine):
            say(line)

    say("")
    say(released)
    say("")
    if BULK not in providers:
        say(
            "trigger: not judged: the psutil figures are reported, not judged (I56); the bulk "
            "prototype did not run"
        )
        return 0
    active = ACTIVE_S if ACTIVE_S in intervals else min(intervals)
    if (active, idle) != (ACTIVE_S, IDLE_S):
        say(
            f"(the {active:g} s and {idle:g} s runs stand in for 2 s and 5 s: a smoke run, "
            "not evidence)"
        )
    cpu_active = at_300(runs, BULK, active, "cpu_ms")
    cpu_idle = at_300(runs, BULK, idle, "cpu_ms")
    privates = [at_300(runs, BULK, i, "private_max") for i in intervals]
    if cpu_active is None or cpu_idle is None or None in privates:
        say("trigger: not judged: the 300-process figures need two points")
        return 0
    private = max(p for p in privates if p is not None)
    say(describe_trigger(trigger(cpu_active, cpu_idle, private)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
