"""Probe 2, the bulk snapshot and the Rust trigger (P0-W6-T2, gate P0.9, decision B2).

The script is loaded by path, because scripts/ is not a package. Every SYSTEM_PROCESS_INFORMATION
buffer here is synthetic: packed in the test at the offsets documented for 64-bit Windows, never
read from a real machine (docs/PLAN.md 7.3.1). The buffers are packed with struct, not with the
script's own structures, so a wrong field offset in the script fails the parser test as well as
the layout test. Every recorded figure is made up for the test, in the shape the probe records it.
"""

from __future__ import annotations

import ctypes
import functools
import importlib.util
import re
import struct
import sys
from pathlib import Path
from types import ModuleType

import psutil
import pytest

from submeter.collector.sampler import Sampler
from submeter.core.models import SystemCounters

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "probes" / "bulk_snapshot.py"

# The layout of SYSTEM_PROCESS_INFORMATION on 64-bit Windows.
# Source: Microsoft Learn, "NtQuerySystemInformation function (winternl.h)", which declares the
# structure with ULONG (4 bytes), USHORT (2), KPRIORITY (LONG, 4), HANDLE, PVOID and SIZE_T (8 on
# x64), LARGE_INTEGER (8) and UNICODE_STRING (Length and MaximumLength USHORT, Buffer PWSTR: 16 on
# x64), each aligned to its size (the x64 ABI). Microsoft names the fields it does not describe
# Reserved1[48], Reserved2 to Reserved7[6]; the names used inside them here are those of psutil's
# ntextapi.h and Process Hacker's phnt (ntexapi.h), which read CreateTime, UserTime and KernelTime
# from Reserved1 and the I/O transfer counts from Reserved7.
UNICODE_STRING_SIZE = 16
UNICODE_STRING_OFFSETS = {"Length": 0, "MaximumLength": 2, "Buffer": 8}
PROCESS_INFORMATION_SIZE = 256
PROCESS_INFORMATION_OFFSETS = {
    "NextEntryOffset": 0,  # ULONG
    "NumberOfThreads": 4,  # ULONG
    "WorkingSetPrivateSize": 8,  # Reserved1[48] begins: LARGE_INTEGER
    "HardFaultCount": 16,  # ULONG
    "NumberOfThreadsHighWatermark": 20,  # ULONG
    "CycleTime": 24,  # ULONGLONG
    "CreateTime": 32,  # LARGE_INTEGER, FILETIME units
    "UserTime": 40,  # LARGE_INTEGER, 100 ns units
    "KernelTime": 48,  # LARGE_INTEGER, 100 ns units; Reserved1 ends at 56
    "ImageName": 56,  # UNICODE_STRING
    "BasePriority": 72,  # KPRIORITY
    "UniqueProcessId": 80,  # HANDLE
    "InheritedFromUniqueProcessId": 88,  # Reserved2, PVOID
    "HandleCount": 96,  # ULONG
    "SessionId": 100,  # ULONG
    "UniqueProcessKey": 104,  # Reserved3, PVOID
    "PeakVirtualSize": 112,  # SIZE_T
    "VirtualSize": 120,  # SIZE_T
    "PageFaultCount": 128,  # Reserved4, ULONG
    "PeakWorkingSetSize": 136,  # SIZE_T
    "WorkingSetSize": 144,  # SIZE_T
    "QuotaPeakPagedPoolUsage": 152,  # Reserved5, PVOID
    "QuotaPagedPoolUsage": 160,  # SIZE_T
    "QuotaPeakNonPagedPoolUsage": 168,  # Reserved6, PVOID
    "QuotaNonPagedPoolUsage": 176,  # SIZE_T
    "PagefileUsage": 184,  # SIZE_T: private bytes
    "PeakPagefileUsage": 192,  # SIZE_T
    "PrivatePageCount": 200,  # SIZE_T
    "ReadOperationCount": 208,  # Reserved7[6] begins: LARGE_INTEGER
    "WriteOperationCount": 216,
    "OtherOperationCount": 224,
    "ReadTransferCount": 232,
    "WriteTransferCount": 240,
    "OtherTransferCount": 248,
}
THREAD_INFORMATION_SIZE = 80  # SYSTEM_THREAD_INFORMATION on x64; one per thread follows each entry

FILETIME_PER_S = 10_000_000
FILETIME_UNIX_S = 11_644_473_600
BASE_ADDRESS = 0x0000_01F4_2A00_0000  # where the synthetic buffer pretends the kernel wrote it
TIMEOUT_S = 60.0  # docs/PLAN.md 7.1 rule 3: every process a test starts has a timeout


@functools.cache
def load() -> ModuleType:
    spec = importlib.util.spec_from_file_location("probe_bulk_snapshot", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module  # dataclasses look their module up here
    spec.loader.exec_module(module)
    return module


def filetime(unix_s: float) -> int:
    return round((unix_s + FILETIME_UNIX_S) * FILETIME_PER_S)


def entry(
    *,
    pid: int,
    name: str,
    parent: int = 0,
    threads: int = 1,
    handles: int = 0,
    session: int = 1,
    created: int = 0,
    user: int = 0,
    kernel: int = 0,
    private: int = 0,
    working_set: int = 0,
    read: int = 0,
    write: int = 0,
) -> dict[str, int | str]:
    return {
        "UniqueProcessId": pid,
        "name": name,
        "InheritedFromUniqueProcessId": parent,
        "NumberOfThreads": threads,
        "HandleCount": handles,
        "SessionId": session,
        "CreateTime": created,
        "UserTime": user,
        "KernelTime": kernel,
        "PagefileUsage": private,
        "PrivatePageCount": private,
        "WorkingSetSize": working_set,
        "ReadTransferCount": read,
        "WriteTransferCount": write,
    }


def pack(entries: list[dict[str, int | str]]) -> bytearray:
    """A SYSTEM_PROCESS_INFORMATION buffer: each entry, its threads, then its UTF-16 name.

    The name's Buffer is an address, BASE_ADDRESS plus its offset, as the kernel writes it. An
    empty name has a null Buffer, as the Idle process's does.
    """
    chunks: list[bytearray] = []
    offset = 0
    for index, values in enumerate(entries):
        name = str(values["name"]).encode("utf-16-le")
        threads = int(values["NumberOfThreads"])
        name_at = PROCESS_INFORMATION_SIZE + threads * THREAD_INFORMATION_SIZE
        size = name_at + len(name) + 2  # the name ends with a UTF-16 NUL
        size += -size % 8  # each entry starts on an 8-byte boundary
        chunk = bytearray(size)
        following = 0 if index == len(entries) - 1 else size  # 0 ends the chain
        struct.pack_into("<I", chunk, PROCESS_INFORMATION_OFFSETS["NextEntryOffset"], following)
        for field in ("NumberOfThreads", "HandleCount", "SessionId"):
            struct.pack_into("<I", chunk, PROCESS_INFORMATION_OFFSETS[field], int(values[field]))
        for field in (
            "CreateTime",
            "UserTime",
            "KernelTime",
            "UniqueProcessId",
            "InheritedFromUniqueProcessId",
            "PagefileUsage",
            "PrivatePageCount",
            "WorkingSetSize",
            "ReadTransferCount",
            "WriteTransferCount",
        ):
            struct.pack_into("<Q", chunk, PROCESS_INFORMATION_OFFSETS[field], int(values[field]))
        image = PROCESS_INFORMATION_OFFSETS["ImageName"]
        buffer_address = BASE_ADDRESS + offset + name_at if name else 0
        struct.pack_into("<HH", chunk, image, len(name), len(name) + 2 if name else 0)
        struct.pack_into("<Q", chunk, image + UNICODE_STRING_OFFSETS["Buffer"], buffer_address)
        chunk[name_at : name_at + len(name)] = name
        chunks.append(chunk)
        offset += size
    return bytearray(b"".join(chunks))


def system(busy_s: float) -> SystemCounters:
    return SystemCounters(
        logical_cores=4,
        cpu_busy_s=(busy_s,) * 4,
        memory_total_bytes=16 * 1024**3,
        memory_available_bytes=8 * 1024**3,
    )


def test_the_structure_layout_matches_64_bit_windows() -> None:
    probe = load()
    assert ctypes.sizeof(probe.UNICODE_STRING) == UNICODE_STRING_SIZE
    for field, offset in UNICODE_STRING_OFFSETS.items():
        assert getattr(probe.UNICODE_STRING, field).offset == offset, field
    assert ctypes.sizeof(probe.SYSTEM_PROCESS_INFORMATION) == PROCESS_INFORMATION_SIZE
    for field, offset in PROCESS_INFORMATION_OFFSETS.items():
        assert getattr(probe.SYSTEM_PROCESS_INFORMATION, field).offset == offset, field
    for structure in (probe.UNICODE_STRING, probe.SYSTEM_PROCESS_INFORMATION):
        for field, kind, *_ in structure._fields_:  # fixed widths only: no wintypes, no c_wchar
            allowed = (ctypes.c_uint16, ctypes.c_uint32, ctypes.c_int32, ctypes.c_uint64)
            assert kind in allowed or kind is probe.UNICODE_STRING, (structure.__name__, field)


def test_the_parser_reads_a_synthetic_buffer() -> None:
    probe = load()
    created = filetime(1_795_000_000.25)
    buffer = pack(
        [
            entry(pid=0, name="", threads=4, user=0, kernel=90_000_000_000),
            entry(
                pid=4,
                name="System",
                threads=3,
                handles=5_000,
                session=0,
                created=filetime(1_794_000_000.0),
                kernel=12_345_678,
                private=200_704,
                working_set=1_048_576,
            ),
            entry(
                pid=13_572,
                name="naïve-☃.exe",
                parent=4,
                threads=2,
                handles=321,
                created=created,
                user=31_250_000,
                kernel=15_625_000,
                private=52_428_800,
                working_set=73_400_320,
                read=4_096_000,
                write=8_192,
            ),
        ]
    )
    entries = probe.parse(buffer, BASE_ADDRESS)
    assert [e.pid for e in entries] == [4, 13_572]  # the Idle process, pid 0, is left out
    system_entry, process = entries
    assert system_entry.name == "System"
    assert (system_entry.threads, system_entry.handles, system_entry.session_id) == (3, 5_000, 0)
    assert (system_entry.user_time, system_entry.kernel_time) == (0, 12_345_678)
    assert process.name == "naïve-☃.exe"  # UTF-16-LE, read through the name's address
    assert process.parent_pid == 4
    assert (process.threads, process.handles, process.session_id) == (2, 321, 1)
    assert process.create_time == created
    assert (process.user_time, process.kernel_time) == (31_250_000, 15_625_000)
    assert (process.private_bytes, process.working_set_bytes) == (52_428_800, 73_400_320)
    assert (process.read_bytes, process.write_bytes) == (4_096_000, 8_192)


def test_the_prototype_snapshot_places_its_stamps_on_the_interval_clock() -> None:
    probe = load()
    old = filetime(1_700_000_000.5)
    born = filetime(1_796_000_001.0)  # 1 s after the first snapshot's taken_at
    first_buffer = pack(
        [
            entry(pid=0, name=""),
            entry(pid=900, name="old.exe", created=old, user=10_000_000, kernel=5_000_000),
        ]
    )
    second_buffer = pack(
        [
            entry(pid=0, name=""),
            entry(pid=900, name="old.exe", created=old, user=12_000_000, kernel=5_000_000),
            entry(
                pid=901, name="new.exe", parent=900, created=born, user=3_000_000, kernel=2_000_000
            ),
        ]
    )
    first = probe.to_snapshot(
        probe.parse(first_buffer, BASE_ADDRESS),
        taken_at=1_796_000_000.0,
        monotonic=1000.0,
        system=system(100.0),
    )
    second = probe.to_snapshot(
        probe.parse(second_buffer, BASE_ADDRESS),
        taken_at=1_796_000_002.0,
        monotonic=1002.0,
        system=system(101.0),
    )
    assert {p.key.pid: p.key.started for p in second.processes} == {900: old, 901: born}
    assert all(type(p.key.started) is int for p in second.processes)
    for snapshot in (first, second):
        assert snapshot.started_per_s == 10_000_000
        assert snapshot.started_origin_s == snapshot.monotonic - (
            snapshot.taken_at + 11_644_473_600
        )
    sampler = Sampler()
    assert sampler.ingest(first) is None
    batch = sampler.ingest(second)
    assert batch is not None
    samples = {sample.key.pid: sample for sample in batch.processes}
    assert samples[901].first_seen
    assert samples[901].cpu_s == pytest.approx(0.5)  # born in the interval: its CPU is credited
    assert not samples[900].first_seen
    assert samples[900].cpu_s == pytest.approx(0.2)


def test_the_300_process_figure_from_two_points() -> None:
    # Recorded: 212 processes at 17.0 ms per tick, then 362 (150 more) at 29.0 ms per tick.
    # The straight line through them rises 0.08 ms per process, so 300 processes cost 24.04 ms.
    probe = load()
    assert probe.at_count((212, 17.0), (362, 29.0), 300) == pytest.approx(24.04)
    assert probe.at_count((362, 29.0), (212, 17.0), 300) == pytest.approx(24.04)


@pytest.mark.parametrize(
    ("cpu_2s_ms", "cpu_5s_ms", "private_bytes", "fired"),
    [
        pytest.param(61.0, 49.0, 83_886_080, ["cpu_at_2s"], id="cpu_at_2s"),
        pytest.param(59.0, 51.0, 83_886_080, ["cpu_at_5s"], id="cpu_at_5s"),
        pytest.param(59.0, 49.0, 83_886_081, ["private_bytes"], id="private_bytes"),
        pytest.param(59.0, 49.0, 83_886_080, [], id="none"),
    ],
)
def test_the_trigger_decision(
    cpu_2s_ms: float, cpu_5s_ms: float, private_bytes: int, fired: list[str]
) -> None:
    # Figures for the bulk prototype at 300 processes: CPU ms per tick at 2 s and at 5 s, and
    # the largest private bytes. Each limit fires only when the figure is over it.
    probe = load()
    decision = probe.trigger(cpu_2s_ms, cpu_5s_ms, private_bytes)
    assert decision.fires is bool(fired)
    assert [breach.limit for breach in decision.breaches] == fired
    text = probe.describe_trigger(decision)
    threshold = {"cpu_at_2s": "60 ms", "cpu_at_5s": "50 ms", "private_bytes": "83,886,080"}
    for limit in fired:
        assert threshold[limit] in text
    assert ("fires" in text) is bool(fired)


def smoke(provider: str, folder: Path, capsys: pytest.CaptureFixture[str]) -> str:
    """Run the probe for 3 ticks of 0.1 s at each point, with 2 extra idle processes."""
    probe = load()
    before = {child.pid for child in psutil.Process().children()}
    code = probe.main(
        [
            "--providers",
            provider,
            "--run-s",
            "0.3",
            "--intervals",
            "0.1",
            "--extra",
            "2",
            "--uss-top",
            "3",
            "--folder",
            str(folder),
            "--timeout-s",
            str(TIMEOUT_S),
        ]
    )
    out = capsys.readouterr().out
    with capsys.disabled():  # the CI log keeps what the probe printed
        print()
        print(out)
    assert code == 0, out
    runs = re.split(r"^run \d+:", out, flags=re.MULTILINE)[1:]
    assert len(runs) == 2, out  # the machine's own count, then 2 more processes
    for run in runs:
        ticks = re.findall(r"^tick (\d+): (\d+) processes, .* ms", run, flags=re.MULTILINE)
        assert [int(n) for n, _ in ticks] == [1, 2, 3], run
        assert all(int(count) > 0 for _, count in ticks), run
    assert "300 processes" in out
    assert "extra processes: 2 started, 2 exited on their own" in out
    assert not any(folder.iterdir())  # the raw files are deleted at the end
    after = {child.pid for child in psutil.Process().children()}
    assert after <= before  # the extra processes have gone
    return out


def test_a_smoke_run_with_psutil(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    out = smoke("psutil", tmp_path, capsys)
    assert "trigger: not judged" in out  # the psutil figures are reported, not judged (I56)


@pytest.mark.skipif(
    sys.platform != "win32", reason="NtQuerySystemInformation exists only on Windows"
)
def test_a_smoke_run_with_the_bulk_prototype(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    out = smoke("bulk", tmp_path, capsys)
    assert re.search(r"^trigger: (fires|does not fire)", out, flags=re.MULTILINE), out
