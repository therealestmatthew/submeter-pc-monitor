"""A process provider built on psutil. It runs on every platform.

This is the fallback and the cross-check, not the hot path: it asks about one
process at a time, which is too slow for a 1-second cadence on a busy machine.
The Windows bulk snapshot and the Linux /proc reader replace it there, and
tests compare their figures with this one.

A process that cannot be read fully is still returned, marked restricted, so
it is counted and never silently dropped. A CPU time it cannot read is None,
never a stand-in 0. A process whose start time cannot be read has no key, so it
is only counted, in the Snapshot's start_unread_processes (I42 (b)).

The start stamp is the platform's integer, never psutil's create_time() float:
on Linux the clock ticks from boot in field 22 of /proc/PID/stat, and on Windows
the CreateTime FILETIME that GetProcessTimes returns. The float cannot carry a
FILETIME (its spacing near 1.8e9 s is 2.4e-7 s, wider than 100 ns), and on Linux
psutil derives it from the wall clock, so a clock step moves it. The stamp is read
once for each new pid and kept while psutil's float for that pid is unchanged.
"""

from __future__ import annotations

import ctypes
import os
import sys
import time
from collections.abc import Mapping
from typing import Final

import psutil

from submeter.core.models import (
    Availability,
    Capability,
    ProcessCounters,
    ProcessKey,
    Snapshot,
    SystemCounters,
)

# Beside psutil's own errors, its Linux parsers let these through for a malformed /proc entry.
_FAILED = (psutil.Error, OSError, RuntimeError, ValueError)
FILETIME_PER_S: Final = 10_000_000  # a FILETIME counts 100 ns units
FILETIME_UNIX_S: Final = 11_644_473_600  # seconds from 1601-01-01 to 1970-01-01, both UTC

if sys.platform == "linux":
    _CLOCK_TICKS: int | None = os.sysconf("SC_CLK_TCK")  # the unit of the /proc/PID/stat times
else:
    _CLOCK_TICKS = None


def _clocks() -> tuple[float, float | None]:
    """The interval clock, which counts suspend, and the clock that stops during it, if read."""
    if sys.platform == "linux":
        return time.clock_gettime(time.CLOCK_BOOTTIME), time.clock_gettime(time.CLOCK_MONOTONIC)
    if sys.platform == "win32":  # accurate to a clock tick only, so it never times an interval
        awake = ctypes.c_ulonglong()  # 100 ns units
        ctypes.windll.kernel32.QueryUnbiasedInterruptTime(ctypes.byref(awake))
        return time.monotonic(), awake.value / 1e7
    return time.monotonic(), None


def start_ticks(stat: bytes) -> int:
    """Field 22 of a /proc/PID/stat line: the clock ticks from boot to the process's start.

    Field 2, the command name, may hold spaces and parentheses, so the fields are counted
    from the last ')'. Field 3 is the first one after it.
    """
    return int(stat[stat.rindex(b")") + 1 :].split()[22 - 3])


def boot_id() -> str | None:
    """Linux's id of the running boot, which Linux start stamps count from; None elsewhere."""
    if sys.platform != "linux":
        return None
    try:
        with open("/proc/sys/kernel/random/boot_id", encoding="ascii") as handle:
            return handle.read().strip() or None
    except OSError:
        return None


if sys.platform == "win32":
    from ctypes import wintypes

    _QUERY_LIMITED: Final = 0x1000  # PROCESS_QUERY_LIMITED_INFORMATION, open to a standard user
    _NO_SUCH_PROCESS: Final = 87  # ERROR_INVALID_PARAMETER: OpenProcess found no such pid
    _kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    _kernel32.OpenProcess.restype = wintypes.HANDLE
    _kernel32.OpenProcess.argtypes = (wintypes.DWORD, wintypes.BOOL, wintypes.DWORD)
    _kernel32.GetProcessTimes.restype = wintypes.BOOL
    _kernel32.GetProcessTimes.argtypes = (
        wintypes.HANDLE,
        *[ctypes.POINTER(wintypes.FILETIME)] * 4,
    )
    _kernel32.CloseHandle.restype = wintypes.BOOL
    _kernel32.CloseHandle.argtypes = (wintypes.HANDLE,)

    def _create_time(pid: int) -> int:
        """CreateTime from GetProcessTimes, on a handle that may only query (R126).

        A refused open raises, and is never retried with more rights.
        """
        handle = _kernel32.OpenProcess(_QUERY_LIMITED, False, pid)
        if not handle:
            error = ctypes.get_last_error()
            if error == _NO_SUCH_PROCESS:
                raise ProcessLookupError(f"no process {pid}")
            raise ctypes.WinError(error)
        try:
            created, exited, kernel, user = (wintypes.FILETIME() for _ in range(4))
            if not _kernel32.GetProcessTimes(
                handle,
                ctypes.byref(created),
                ctypes.byref(exited),
                ctypes.byref(kernel),
                ctypes.byref(user),
            ):
                raise ctypes.WinError(ctypes.get_last_error())
        finally:
            _kernel32.CloseHandle(handle)
        return created.dwHighDateTime << 32 | created.dwLowDateTime


def start_stamp(pid: int) -> int:
    """The platform's integer start stamp of a running process.

    Raises ProcessLookupError or FileNotFoundError when the process has gone, and another
    OSError when the read is refused. On a system other than Linux and Windows no integer
    stamp is read, so there every process is only counted.
    """
    if sys.platform == "linux":
        with open(f"/proc/{pid}/stat", "rb") as handle:
            return start_ticks(handle.read())
    if sys.platform == "win32":
        return _create_time(pid)
    raise OSError(f"no integer start stamp is read on {sys.platform}")


def _stamp_clock(taken_at: float, monotonic: float) -> tuple[int | None, float]:
    """Units per second of the start stamps, and where stamp 0 falls on the interval clock."""
    if sys.platform == "linux":  # ticks from boot, and CLOCK_BOOTTIME counts from boot
        return _CLOCK_TICKS, 0.0
    if sys.platform == "win32":  # CreateTime is wall-clock time, so a clock step moves it (CQ-11)
        return FILETIME_PER_S, monotonic - (taken_at + FILETIME_UNIX_S)
    return None, 0.0


class PsutilProvider:
    name = "process.psutil"

    def __init__(self, *, read_cwd: bool = False) -> None:
        self._read_cwd = read_cwd
        self._seen = 0
        self._restricted = 0
        self._unread = 0
        self._stamps: dict[int, tuple[float, int]] = {}  # pid: (psutil's float, its stamp)
        self._boot_id = boot_id()

    def capability(self) -> Capability:
        if self._restricted or self._unread:
            notes = []
            if self._restricted:
                notes.append(f"{self._restricted} of {self._seen} processes not fully readable")
            if self._unread:
                notes.append(f"{self._unread} without a readable start time, not keyed")
            return Capability(name=self.name, status=Availability.PARTIAL, note="; ".join(notes))
        return Capability(name=self.name, status=Availability.FULL)

    def snapshot(self) -> Snapshot:
        taken_at, (monotonic, awake) = time.time(), _clocks()
        # On Windows pid 0 is the Idle process: its CPU time is the machine's idle time.
        listed = (p for p in psutil.process_iter() if not (sys.platform == "win32" and p.pid == 0))
        known, self._stamps, self._unread = self._stamps, {}, 0  # stamps of exited pids go
        processes = [c for c in (self._read(p, known) for p in listed) if c is not None]
        self._seen = len(processes)
        self._restricted = sum(1 for c in processes if c.restricted)
        per_s, origin = _stamp_clock(taken_at, monotonic)
        return Snapshot(
            taken_at=taken_at,
            monotonic=monotonic,
            awake=awake,
            processes=tuple(processes),
            system=self._system(),
            boot_id=self._boot_id,
            start_unread_processes=self._unread,
            started_per_s=per_s,
            started_origin_s=origin,
        )

    def _key(self, process: psutil.Process, known: Mapping[int, tuple[float, int]]) -> ProcessKey:
        """The process's key, its stamp re-read only when psutil's float for the pid changed."""
        seen = process.create_time()  # compared with the cached float only, never the stamp
        cached = known.get(process.pid)
        if cached is not None and cached[0] == seen:
            stamp = cached[1]
        else:
            try:
                stamp = start_stamp(process.pid)
            except (FileNotFoundError, ProcessLookupError) as gone:
                raise psutil.NoSuchProcess(process.pid) from gone
        self._stamps[process.pid] = (seen, stamp)
        return ProcessKey(pid=process.pid, started=stamp)

    def _read(
        self, process: psutil.Process, known: Mapping[int, tuple[float, int]]
    ) -> ProcessCounters | None:
        key: ProcessKey | None = None
        try:
            with process.oneshot():
                key = self._key(process, known)
                return self._counters(process, key)
        except (psutil.NoSuchProcess, psutil.ZombieProcess):
            return None
        except _FAILED:  # one process failing must not cost the whole snapshot
            if key is None:  # no start time, so no key: only counted (I42 (b))
                self._unread += 1
                return None
            return ProcessCounters(key=key, cpu_s=None, memory_bytes=0, restricted=True)

    def _counters(self, process: psutil.Process, key: ProcessKey) -> ProcessCounters:
        restricted = False
        cpu_s: float | None = None
        try:
            times = process.cpu_times()
            cpu_s = times.user + times.system
        except psutil.NoSuchProcess:
            raise
        except _FAILED:  # refused, or a malformed /proc entry: unavailable, never 0
            restricted = True
        threads: int | None = None
        try:
            memory = process.memory_info()
            # On Windows psutil's vms is PagefileUsage, which equals private bytes.
            memory_bytes = int(memory.vms if sys.platform == "win32" else memory.rss)
            # psutil's Windows thread count queries the whole system for each process.
            threads = None if sys.platform == "win32" else process.num_threads()
        except psutil.NoSuchProcess:
            raise
        except _FAILED:
            memory_bytes, restricted = 0, True
        cmdline: tuple[str, ...] | None = None
        try:
            if sys.platform == "linux" and process.uids().real != os.getuid():
                restricted = True  # Linux shows other users' arguments; keep only the name
            else:
                cmdline = tuple(process.cmdline())
        except psutil.AccessDenied:
            restricted = True
        except _FAILED:  # a zombie included: its CPU is still readable
            pass
        read_bytes: int | None = None
        write_bytes: int | None = None
        io_counters = getattr(process, "io_counters", None)  # psutil has none on macOS
        if io_counters is not None:
            try:
                io = io_counters()
                read_bytes, write_bytes = int(io.read_bytes), int(io.write_bytes)
            except psutil.AccessDenied:
                restricted = True
            except _FAILED:
                pass
        name = process.name()
        try:  # name() is the program's own title on Linux, so exe comes from exe()
            exe = os.path.basename(process.exe()) or name
        except _FAILED:
            exe = name
        cwd: str | None = None
        if self._read_cwd:
            try:
                cwd = process.cwd()
            except psutil.AccessDenied:
                restricted = True
            except _FAILED:
                pass
        return ProcessCounters(
            key=key,
            parent_pid=process.ppid(),
            exe=exe,
            name=name,
            cmdline=cmdline,
            cwd=cwd,
            cpu_s=cpu_s,
            io_read_bytes=read_bytes,
            io_write_bytes=write_bytes,
            memory_bytes=memory_bytes,
            threads=threads,
            restricted=restricted,
        )

    @staticmethod
    def _system() -> SystemCounters:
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
