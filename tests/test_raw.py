"""Tests for the raw store: the collector's day files, their rows and how they are read."""

from __future__ import annotations

import random
from contextlib import closing
from datetime import date
from pathlib import Path

import pytest
from builders import (
    DAY0,
    HOUR,
    batch,
    cpu_total,
    proc,
    process,
    snap,
    workload,
    workload_store,
)

from submeter.collector.sampler import Sampler
from submeter.store.files import FileMap
from submeter.store.raw import RawFile, RawStore, open_read_only


def test_raw_file_keeps_sums_exact_and_secrets_out(tmp_path: Path) -> None:
    sampler, raw = Sampler(), RawFile(tmp_path / "day.db")
    secret = "sk-abcdefghijklmnopqrstuvwx"
    total, cpu = 0.0, [0.0, 0.0, 0.0]
    sampler.ingest(
        snap(1000, [proc(i, 0.0, cmdline=("tool", "--api-key", secret)) for i in range(3)])
    )
    rng = random.Random(3)
    for tick in range(1, 121):
        cpu = [value + (rng.random() * 0.002 if index else 0.3) for index, value in enumerate(cpu)]
        batch = sampler.ingest(
            snap(
                1000 + tick,
                [proc(i, cpu[i], cmdline=("tool", "--api-key", secret)) for i in range(3)],
            )
        )
        assert batch is not None
        total += cpu_total(batch.processes)
        raw.write(
            batch,
            [workload(batch.taken_at, cpu_total(batch.processes))],
            {},
            keyframe=tick == 1,
        )
    rows = raw.count("process_raw")
    raw.close(at=1120)
    reopened = RawFile(tmp_path / "day.db")
    assert reopened.process_cpu_total() == pytest.approx(total)  # suppressed rows lost nothing
    assert 120 < rows < 3 * 120  # the busy process is written every tick, the idle two are not
    assert reopened.count("command") == 1 and reopened.count("process") == 3
    assert len(RawFile.workload_samples(tmp_path / "day.db", 1000, 1121)) == 120
    reopened.close()
    assert secret.encode() not in (tmp_path / "day.db").read_bytes()


def test_raw_store_rolls_over_at_utc_midnight_and_marks_gaps(tmp_path: Path) -> None:
    files = FileMap.discover({"SUBMETER_HOME": str(tmp_path)})
    store, sampler = RawStore(files, keyframe_interval_s=600), Sampler()
    sampler.ingest(snap(DAY0 - 2, [proc(1, 0.0)]))
    for at in (DAY0 - 1, DAY0 + 1, DAY0 + 5000):  # the last one is a gap of over an hour
        batch = sampler.ingest(snap(at, [proc(1, at - DAY0 + 10)]))
        assert batch is not None
        store.write(batch, [workload(at, 1.0)], {})
    store.close()
    assert sorted(path.name for path in files.raw_dir.glob("*.db")) == [
        "2026-11-19.db",
        "2026-11-20.db",
    ]
    today = RawFile(files.raw_file(date(2026, 11, 20)))
    assert today.count("gap") == 1 and today.count("process_raw") == 2
    today.close()


def test_reading_a_raw_file_never_writes_to_it(tmp_path: Path) -> None:
    """R91: the reader opens the file read-only, so the collector stays its only writer."""
    with pytest.raises(FileNotFoundError):
        RawFile.workload_samples(tmp_path / "2026-11-21.db", DAY0, DAY0 + HOUR)
    assert list(tmp_path.iterdir()) == []
    writer = RawFile(tmp_path / "day.db")
    for k in range(1, 11):
        writer.write(batch(DAY0 + k, 1.0), [workload_store(DAY0 + k, 0.5, 1.0)], {})
    wal = tmp_path / "day.db-wal"
    size = wal.stat().st_size
    assert len(RawFile.workload_samples(writer.path, DAY0, DAY0 + HOUR)) == 10
    assert wal.stat().st_size == size > 0
    writer.close()


def test_undecodable_text_and_a_failed_write_do_not_stop_later_writes(tmp_path: Path) -> None:
    """R54: undecodable text no longer fails every write, and a failed write is undone whole."""
    raw = RawFile(tmp_path / "day.db", redaction="scrub")
    odd = process(1, 0.0, exe="t\udcffl", cmdline=("tool", "caf\udce9"))
    for k in range(1, 4):
        raw.write(batch(DAY0 + k, 1.0, processes=(odd,)), [workload_store(DAY0 + k, 0.0, 1.0)], {})
    huge = process(3, 0.5, memory_bytes=2**63)  # SQLite cannot store it, so the write fails
    with pytest.raises(OverflowError):
        raw.write(batch(DAY0 + 4, 1.0, processes=(process(2, 0.5), huge)), [], {})
    raw.write(batch(DAY0 + 5, 1.0, processes=(process(2, 0.5),)), [], {})
    assert (raw.count("workload_raw"), raw.count("process"), raw.process_cpu_total()) == (3, 2, 0.5)
    raw.close()
    assert b"tool caf\\udce9" in raw.path.read_bytes() and b"t\\udcffl" in raw.path.read_bytes()


def test_a_quiet_process_gets_a_row_each_minute_and_none_crosses_an_hour(tmp_path: Path) -> None:
    """R90: CPU held for a quiet process is written within 60 s and at the last tick of an hour."""
    raw, hour = RawFile(tmp_path / "day.db"), DAY0 + HOUR
    for at in range(int(hour) - 99, int(hour) + 101):  # 0.1% of a core at 1 s ticks
        raw.write(batch(float(at), 1.0, processes=(process(1, 0.001),)), [], {})
    with closing(open_read_only(raw.path)) as db:
        rows = db.execute("SELECT ts - ?, cpu_s FROM process_raw ORDER BY ts", (hour,)).fetchall()
    raw.close()
    held = [(-99, 0.001), (-39, 0.06), (-1, 0.038), (59, 0.06)]  # first seen, 60 s, hour, 60 s
    assert [(ts, round(cpu, 9)) for ts, cpu in rows] == held


def test_start_stamps_are_stored_as_integers(tmp_path: Path) -> None:
    """R56: a start stamp is the platform's integer, in INTEGER columns."""
    sampler, raw = Sampler(), RawFile(tmp_path / "day.db")
    sampler.ingest(snap(1000, [proc(1, 0.0, started=100)]))
    written = sampler.ingest(snap(1001, [proc(1, 1.0, started=100)]))
    assert written is not None
    raw.write(written, [], {}, keyframe=True)
    raw.close()
    with closing(open_read_only(raw.path)) as db:
        for table in ("process", "process_raw"):
            kinds = db.execute(f"SELECT DISTINCT typeof(started) FROM {table}").fetchall()
            declared = {row[1]: row[2] for row in db.execute(f"PRAGMA table_info({table})")}
            assert (kinds, declared["started"]) == ([("integer",)], "INTEGER"), table


def test_the_boot_id_is_kept_in_the_meta_table(tmp_path: Path) -> None:
    """C5: Linux start stamps count from a boot, so the file names the boot."""
    boot = "0b5e6f2a-3c41-4d7e-9a18-5f2c7b9d0e64"  # made up for the test
    sampler, raw = Sampler(), RawFile(tmp_path / "day.db")
    sampler.ingest(snap(1000, [proc(1, 0.0)]).model_copy(update={"boot_id": boot}))
    written = sampler.ingest(snap(1001, [proc(1, 1.0)]).model_copy(update={"boot_id": boot}))
    assert written is not None
    raw.write(written, [], {}, keyframe=True)
    raw.close()
    with closing(open_read_only(raw.path)) as db:
        kept = db.execute("SELECT value FROM meta WHERE key = 'boot_id'").fetchall()
    assert kept == [(boot,)]


def _process_rows(path: Path) -> list[tuple[float, int, float, int, int]]:
    """Every process_raw row as (ts, pid, cpu_s, memory_bytes, keyframe), in time order."""
    with closing(open_read_only(path)) as db:
        return db.execute(
            "SELECT ts, pid, cpu_s, memory_bytes, keyframe FROM process_raw ORDER BY ts, pid"
        ).fetchall()


def test_cpu_pending_when_a_process_exits_is_written_at_its_exit(tmp_path: Path) -> None:
    """R110, raw CPU pending at exit. Mutant caught: the pending CPU thrown away when a process
    exits. The row is there before the file closes, at the tick that reports the exit."""
    raw, quiet = RawFile(tmp_path / "day.db"), process(1, 0.001)
    for k in range(1, 5):  # first seen, then 0.1% of a core: under the change threshold
        raw.write(batch(DAY0 + k, 1.0, processes=(quiet,)), [], {})
    raw.write(batch(DAY0 + 5, 1.0, exited=(quiet.key,)), [], {})
    assert raw.process_cpu_total() == pytest.approx(0.004)
    rows = _process_rows(raw.path)
    raw.close(at=DAY0 + 5)
    assert [(ts - DAY0, round(cpu, 9)) for ts, _, cpu, _, _ in rows] == [(1, 0.001), (5, 0.003)]


def test_cpu_pending_at_midnight_and_at_close_reaches_the_file(tmp_path: Path) -> None:
    """R110, raw CPU pending at rollover and at close. Mutants caught: the CPU a quiet process
    had pending thrown away when the store moves to the next day's file; and when the store
    closes."""
    files = FileMap.discover({"SUBMETER_HOME": str(tmp_path)})
    store, quiet = RawStore(files), process(1, 0.001)
    for at in (DAY0 - 3, DAY0 - 2, DAY0 - 1, DAY0 + 1, DAY0 + 2, DAY0 + 3):
        store.write(batch(at, 1.0, processes=(quiet,)), [], {})
    store.close()
    yesterday = _process_rows(files.raw_file(date(2026, 11, 19)))
    today = _process_rows(files.raw_file(date(2026, 11, 20)))
    assert [(ts - DAY0, round(cpu, 9)) for ts, _, cpu, _, _ in yesterday] == [
        (-3, 0.001),
        (-1, 0.002),
    ]
    assert [(ts - DAY0, round(cpu, 9)) for ts, _, cpu, _, _ in today] == [(1, 0.001), (3, 0.002)]


def test_a_keyframe_follows_each_keyframe_interval(tmp_path: Path) -> None:
    """R110, a keyframe after the first. Mutant caught: no keyframe after the one that opens a
    file. An idle process with steady memory gets a row only at each keyframe."""
    files = FileMap.discover({"SUBMETER_HOME": str(tmp_path)})
    store, idle = RawStore(files, keyframe_interval_s=60.0), process(1, 0.0)
    for k in range(131):
        store.write(batch(DAY0 + k, 1.0, processes=(idle,)), [], {})
    store.close()
    rows = _process_rows(files.raw_file(date(2026, 11, 20)))
    assert [(ts - DAY0, keyframe) for ts, _, _, _, keyframe in rows] == [(0, 1), (60, 1), (120, 1)]


def test_a_memory_change_of_the_threshold_writes_a_row(tmp_path: Path) -> None:
    """R110, a memory change writing a row. Mutant caught: no row when only memory moved.
    A move of the threshold or more writes a row; a smaller one does not."""
    step = 8 * 1024**2
    raw = RawFile(tmp_path / "day.db", memory_step=step)
    for k, memory in enumerate((100 * step, 100 * step, 101 * step, 101 * step + step // 2), 1):
        raw.write(batch(DAY0 + k, 1.0, processes=(process(1, 0.0, memory_bytes=memory),)), [], {})
    rows = _process_rows(raw.path)
    raw.close()
    assert [(ts - DAY0, memory) for ts, _, _, memory, _ in rows] == [
        (1, 100 * step),
        (3, 101 * step),
    ]


def test_the_file_is_in_wal_mode_and_names_each_process_workload(tmp_path: Path) -> None:
    """R110, WAL mode. Mutants caught: the file left in rollback-journal mode; the workload the
    attributor gave a process not stored with it."""
    raw = RawFile(tmp_path / "day.db")
    tagged, other = process(1, 0.5), process(2, 0.5)
    raw.write(batch(DAY0, 1.0, processes=(tagged, other)), [], {tagged.key: "browser"})
    raw.close()
    with closing(open_read_only(raw.path)) as db:
        assert db.execute("PRAGMA journal_mode").fetchone() == ("wal",)
        workloads = db.execute("SELECT pid, workload FROM process ORDER BY pid").fetchall()
    assert workloads == [(1, "browser"), (2, "unattributed")]


def test_a_raw_row_with_no_io_comes_back_none(tmp_path: Path) -> None:
    """R42 and R46: NULL is unavailable; the total unit and the missing counts are kept."""
    unread: dict[str, object] = {"io_read_bytes": None, "io_write_bytes": None, "io_missing": 2}
    written = [
        workload_store(DAY0, 0.5, 1.0, workload="agent:run", memory_bytes=None, **unread),
        workload_store(
            DAY0,
            0.25,
            1.0,
            workload="restricted",
            io_read_bytes=4096,
            io_missing=1,
            processes=3,
            cpu_missing=1,
            memory_total_unit_bytes=300 * 1024**2,
            memory_total_unit_age_s=6.0,
            memory_missing=2,
        ),
    ]
    raw = RawFile(tmp_path / "day.db")
    raw.write(batch(DAY0, 1.0), written, {})
    raw.close()
    read = RawFile.workload_samples(raw.path, DAY0, DAY0 + 1)
    assert (read[0].io_read_bytes, read[0].io_write_bytes, read[0].memory_bytes) == (None,) * 3
    assert read == written


def test_a_raw_row_with_no_cpu_comes_back_none(tmp_path: Path) -> None:
    """I15 and I16: a workload none of whose processes had a CPU reading is stored as NULL."""
    written = [workload_store(DAY0, None, 1.0, workload="restricted", processes=3, cpu_missing=3)]
    raw = RawFile(tmp_path / "day.db")
    raw.write(batch(DAY0, 1.0), written, {})
    raw.close()
    assert RawFile.workload_samples(raw.path, DAY0, DAY0 + 1) == written
    with closing(open_read_only(raw.path)) as db:
        assert db.execute("SELECT cpu_s FROM workload_raw").fetchall() == [(None,)]
