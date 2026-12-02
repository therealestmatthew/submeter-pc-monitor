"""Tests for the psutil provider: what it reads, and what it reports when a read fails."""

from __future__ import annotations

import contextlib
import ctypes
import itertools
import os
import sqlite3
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import NamedTuple
from unittest import mock

import psutil
import pytest
from builders import DAY0, batch, fake_process, process

from submeter.attribution.rules import Rule
from submeter.collector.sampler import Sampler
from submeter.core.models import ProcessKey
from submeter.providers.psutil_provider import PsutilProvider
from submeter.store.raw import RawFile

# A /proc/PID/stat line recorded on a Linux machine, its command name replaced by one that holds
# spaces and parentheses, as a program may name itself. Field 22, the start time, is 162302367.
RECORDED_STAT = (
    b"1059569 (a) b (c) R 1059568 1059569 1059568 0 -1 4194304 93 0 0 0 0 0 0 0 20 0 1 0 "
    b"162302367 8646656 443 18446744073709551615 99178035109888 99178035127473 "
    b"140729703267536 0 0 0 0 0 0 0 0 0 17 5 0 0 0 0 0 99178035141264 99178035142760 "
    b"99179012141056 140729703275918 140729703275938 140729703275938 140729703280619 0\n"
)
FILETIME_UNIX = 116_444_736_000_000_000  # 1970-01-01 as a FILETIME: 100 ns units since 1601


@pytest.fixture
def stamps(monkeypatch: pytest.MonkeyPatch) -> mock.Mock:
    """Start stamps for the fake processes, 7000 + pid, from a stand-in that counts its reads."""
    reader = mock.Mock(side_effect=lambda pid: 7_000 + pid)
    monkeypatch.setattr("submeter.providers.psutil_provider.start_stamp", reader, raising=False)
    return reader


def test_failed_reads_keep_the_process(monkeypatch: pytest.MonkeyPatch, stamps: mock.Mock) -> None:
    fakes = [
        fake_process(10, io_counters=OSError(5, "Input/output error"), cwd=ValueError("x")),
        fake_process(11, cmdline=psutil.ZombieProcess(11)),
        fake_process(12, cpu_times=RuntimeError("/proc/PID/stat was empty")),
    ]
    monkeypatch.setattr(psutil, "process_iter", lambda: iter(fakes))
    io_error, zombie, broken = PsutilProvider(read_cwd=True).snapshot().processes
    assert io_error.cpu_s == zombie.cpu_s == 1.5
    assert io_error.io_read_bytes is None and io_error.cwd is None and zombie.cmdline is None
    # the refused CPU read is unavailable, on the process's own key, not a stand-in record
    assert broken.cpu_s is None and broken.restricted and broken.key.started == 7_012


def test_a_refused_io_read_keeps_the_process_marked_restricted(
    monkeypatch: pytest.MonkeyPatch, stamps: mock.Mock
) -> None:
    """R110, the provider keeps an I/O-restricted process. Mutant caught: the process dropped
    from the snapshot when its I/O read is refused. Its CPU and memory are still read."""
    refused = fake_process(10, io_counters=psutil.AccessDenied(10))
    monkeypatch.setattr(psutil, "process_iter", lambda: iter([refused, fake_process(11)]))
    kept, readable = PsutilProvider().snapshot().processes
    assert (kept.key.pid, kept.restricted, kept.cpu_s) == (10, True, 1.5)
    assert (kept.io_read_bytes, kept.io_write_bytes) == (None, None)
    assert kept.memory_bytes in (100, 300)  # rss, or vms on Windows
    assert (readable.key.pid, readable.restricted) == (11, False)


class CpuTimes(NamedTuple):
    """One core's times as psutil.cpu_times(percpu=True) gives them on Linux."""

    user: float
    nice: float
    system: float
    idle: float
    iowait: float
    irq: float
    softirq: float
    steal: float
    guest: float
    guest_nice: float


def test_idle_and_iowait_are_not_counted_as_busy(monkeypatch: pytest.MonkeyPatch) -> None:
    """R110, the provider does not count idle as busy. Mutant caught: idle time added to busy.

    Busy is every field but idle and iowait, less guest time, which Linux already counts in
    user and nice.
    """
    per_core = [
        CpuTimes(100.0, 5.0, 20.0, 1000.0, 7.0, 1.0, 2.0, 0.5, 3.0, 0.25),
        CpuTimes(10.0, 0.0, 5.0, 2000.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0),
    ]
    monkeypatch.setattr(psutil, "cpu_times", lambda percpu=False: per_core)
    monkeypatch.setattr(psutil, "process_iter", lambda: iter([]))
    system = PsutilProvider().snapshot().system
    assert system.logical_cores == 2
    assert system.cpu_busy_s == pytest.approx((128.5, 15.0))


@pytest.mark.parametrize("refused", ["create_time", "open"])
def test_a_process_with_an_unreadable_start_time_is_only_counted(
    monkeypatch: pytest.MonkeyPatch, stamps: mock.Mock, refused: str
) -> None:
    """I42 (b): with no start time there is no key, so the process is counted and not listed."""
    if refused == "create_time":
        unreadable = fake_process(10, create_time=psutil.AccessDenied(10))
    else:  # the open for the stamp is refused
        unreadable = fake_process(10)

        def refuse_pid_10(pid: int) -> int:
            if pid == 10:
                raise PermissionError(5, "Access is denied")
            return 7_000 + pid

        stamps.side_effect = refuse_pid_10
    monkeypatch.setattr(psutil, "process_iter", lambda: iter([unreadable, fake_process(11)]))
    snapshot = PsutilProvider().snapshot()
    assert [counters.key.pid for counters in snapshot.processes] == [11]
    assert snapshot.start_unread_processes == 1


def test_two_reads_of_one_process_give_equal_integer_keys(
    monkeypatch: pytest.MonkeyPatch, stamps: mock.Mock
) -> None:
    """The stamp is read once per new pid and kept while psutil's float for it is unchanged."""
    stamps.side_effect = itertools.count(5_000)  # a second read would give another stamp
    fake = fake_process(10)
    monkeypatch.setattr(psutil, "process_iter", lambda: iter([fake]))
    provider = PsutilProvider()
    first, second = (provider.snapshot().processes[0].key for _ in range(2))
    assert first == second == ProcessKey(pid=10, started=5_000)
    assert type(first.started) is int
    fake.create_time.side_effect = itertools.repeat(200.0)  # the pid now names a new process
    assert provider.snapshot().processes[0].key == ProcessKey(pid=10, started=5_001)


def test_field_22_of_a_recorded_proc_stat_line_is_the_start_stamp() -> None:
    from submeter.providers.psutil_provider import start_ticks

    ticks = start_ticks(RECORDED_STAT)
    assert ticks == 162_302_367 and type(ticks) is int


@pytest.mark.skipif(sys.platform != "win32", reason="GetProcessTimes exists only on Windows")
def test_the_start_stamp_is_the_createtime_getprocesstimes_returns() -> None:
    if sys.platform != "win32":  # the mark skips it first; this tells mypy the system
        return
    from ctypes import wintypes

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.GetCurrentProcess.restype = wintypes.HANDLE
    kernel32.GetProcessTimes.restype = wintypes.BOOL
    kernel32.GetProcessTimes.argtypes = (
        wintypes.HANDLE,
        *[ctypes.POINTER(wintypes.FILETIME)] * 4,
    )
    times = [wintypes.FILETIME() for _ in range(4)]
    assert kernel32.GetProcessTimes(kernel32.GetCurrentProcess(), *map(ctypes.byref, times))
    created = times[0].dwHighDateTime << 32 | times[0].dwLowDateTime
    snapshot = PsutilProvider().snapshot()
    mine = next(counters for counters in snapshot.processes if counters.key.pid == os.getpid())
    assert mine.key.started == created


def test_a_filetime_with_a_sub_second_part_is_stored_unchanged(tmp_path: Path) -> None:
    filetime = 134_397_792_001_234_567  # 22 November 2026 00:00:00.1234567 UTC
    assert filetime.bit_length() == 57
    key = ProcessKey(pid=7, started=filetime)
    raw = RawFile(tmp_path / "day.db")
    sample = process(7, 0.5).model_copy(update={"key": key})
    raw.write(batch(DAY0, 1.0, processes=(sample,)), (), {}, keyframe=True)
    raw.close()
    with contextlib.closing(sqlite3.connect(tmp_path / "day.db")) as db:
        assert db.execute("SELECT started FROM process").fetchall() == [(filetime,)]
        assert db.execute("SELECT started FROM process_raw").fetchall() == [(filetime,)]
    # psutil's create_time() on Windows: seconds since 1970 as a float, whose spacing near
    # 1.8e9 s is 2.4e-7 s, wider than the FILETIME's 100 ns. Taken through it, the stamp moves.
    seconds = (filetime - FILETIME_UNIX) / 10_000_000
    assert round(seconds * 10_000_000) + FILETIME_UNIX == 134_397_792_001_234_568


def test_a_failed_cpu_read_is_no_baseline(
    monkeypatch: pytest.MonkeyPatch, stamps: mock.Mock
) -> None:
    fake, sampler = fake_process(42), Sampler()
    fake.cpu_times.side_effect = [SimpleNamespace(user=500.0, system=0.0), RuntimeError("x")] * 2
    monkeypatch.setattr(psutil, "process_iter", lambda: iter([fake]))
    *_, batch = (sampler.ingest(PsutilProvider().snapshot()) for _ in range(3))
    assert batch is not None and batch.processes[0].cpu_s == 0.0  # not its lifetime 500 s


def test_windows_memory_is_private_bytes(
    monkeypatch: pytest.MonkeyPatch, stamps: mock.Mock
) -> None:
    monkeypatch.setattr(sys, "platform", "win32")
    monkeypatch.setattr(ctypes, "windll", mock.Mock(), raising=False)  # its clock reads 0
    monkeypatch.setattr(psutil, "process_iter", lambda: iter([fake_process(10)]))  # no 'private'
    assert PsutilProvider().snapshot().processes[0].memory_bytes == 300  # vms, not rss


def test_windows_threads_are_unavailable(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, stamps: mock.Mock
) -> None:
    monkeypatch.setattr(sys, "platform", "win32")
    monkeypatch.setattr(ctypes, "windll", mock.Mock(), raising=False)  # its clock reads 0
    fake = fake_process(10)
    monkeypatch.setattr(psutil, "process_iter", lambda: iter([fake]))
    provider, sampler = PsutilProvider(), Sampler()
    sampler.ingest(provider.snapshot())
    batch = sampler.ingest(provider.snapshot())
    assert batch is not None and batch.processes[0].threads is None
    fake.num_threads.assert_not_called()
    raw = RawFile(tmp_path / "raw.db")
    raw.write(batch, (), {}, keyframe=True)
    raw.close()
    with contextlib.closing(sqlite3.connect(tmp_path / "raw.db")) as db:
        assert db.execute("SELECT threads FROM process_raw").fetchall() == [(None,)]


def test_another_users_command_line_is_not_kept_on_linux(
    monkeypatch: pytest.MonkeyPatch, stamps: mock.Mock
) -> None:
    monkeypatch.setattr(sys, "platform", "linux")
    # A Windows host has no clock_gettime, so the Linux clocks get a stand-in.
    monkeypatch.setattr("submeter.providers.psutil_provider._clocks", lambda: (0.0, None))
    monkeypatch.setattr(os, "getuid", lambda: 1000, raising=False)
    own, other = (
        fake_process(pid, uids=SimpleNamespace(real=uid)) for pid, uid in [(1, 1000), (2, 0)]
    )
    monkeypatch.setattr(psutil, "process_iter", lambda: iter([own, other]))
    mine, theirs = PsutilProvider().snapshot().processes
    assert mine.cmdline == ("tool",) and not mine.restricted
    assert theirs.cmdline is None and theirs.restricted


def test_exe_is_the_executable_file_and_name_is_kept_apart(
    monkeypatch: pytest.MonkeyPatch, stamps: mock.Mock
) -> None:
    fake = fake_process(1, exe="/usr/bin/python3.12", name="pytest")
    monkeypatch.setattr(psutil, "process_iter", lambda: iter([fake]))
    provider, sampler = PsutilProvider(), Sampler()
    sampler.ingest(provider.snapshot())
    batch = sampler.ingest(provider.snapshot())
    assert batch is not None and batch.processes[0].exe == "python3.12"
    assert batch.processes[0].name == "pytest"
    assert Rule(workload="x", exe=("python3*",)).matches(batch.processes[0])
    assert Rule(workload="y", name=("pytest",)).matches(batch.processes[0])


def test_windows_idle_process_is_not_read(
    monkeypatch: pytest.MonkeyPatch, stamps: mock.Mock
) -> None:
    monkeypatch.setattr(sys, "platform", "win32")
    monkeypatch.setattr(ctypes, "windll", mock.Mock(), raising=False)  # its clock reads 0
    idle = fake_process(
        0, name="System Idle Process", cpu_times=SimpleNamespace(user=0, system=9e4)
    )
    monkeypatch.setattr(psutil, "process_iter", lambda: iter([idle, fake_process(10)]))
    assert [p.key.pid for p in PsutilProvider().snapshot().processes] == [10]
