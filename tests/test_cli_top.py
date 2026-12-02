"""Tests for `submeter top`, on stubbed snapshots: none of them reads the machine's processes."""

from __future__ import annotations

import json
import os
import time
from collections.abc import Iterator
from pathlib import Path
from types import SimpleNamespace

import pytest
from builders import proc, snap
from typer.testing import CliRunner, Result

from submeter.cli import app
from submeter.cli import top as top_module
from submeter.core.models import Snapshot


def watched(at: float, cpu: float, locked_cpu: float | None) -> Snapshot:
    """Two processes whose I/O cannot be read, Restricted, and one whose I/O can. The
    Restricted two read locked_cpu; None when their CPU cannot be read either."""
    me = os.getpid()
    return snap(
        at,
        [
            proc(me + 1, locked_cpu, exe="locked", restricted=True, cmdline=None),
            proc(me + 2, locked_cpu, exe="locked", restricted=True, cmdline=None),
            proc(me + 3, cpu, exe="tool", io_read_bytes=int(at), io_write_bytes=0),
        ],
    )


def run_top(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *options: str, cpu_read: bool = True
) -> Result:
    """Run `top` over two stubbed snapshots; with cpu_read False the Restricted processes have
    no CPU reading on either."""
    first, second = (1.0, 1.5) if cpu_read else (None, None)
    snapshots: Iterator[Snapshot] = iter(
        [watched(1000.0, 1.0, first), watched(1002.0, 1.5, second)]
    )
    provider = SimpleNamespace(snapshot=lambda: next(snapshots))
    monkeypatch.setattr(top_module, "PsutilProvider", lambda **_: provider)
    monkeypatch.setattr(time, "sleep", lambda _: None)
    monkeypatch.setenv("SUBMETER_HOME", str(tmp_path))  # no rules file: no rule applies
    result = CliRunner().invoke(app, ["top", *options])
    assert result.exit_code == 0, result.output
    return result


def test_top_json_prints_null_for_an_unavailable_figure(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    printed = json.loads(run_top(tmp_path, monkeypatch, "--json").stdout)
    io = {row["workload"]: (row["io_read_bytes"], row["io_write_bytes"]) for row in printed}
    assert io == {"restricted": (None, None), "unattributed": (2, 0)}
    assert [row["io_missing"] for row in printed if row["workload"] == "restricted"] == [2]


def test_top_prints_na_for_an_unavailable_figure(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    lines = run_top(tmp_path, monkeypatch).stdout.splitlines()
    by_name = {line.split()[0]: line for line in lines[1:]}
    assert by_name["restricted"].split()[-3:-1] == ["n/a", "n/a"]  # bytes read, bytes written
    assert "n/a" not in by_name["unattributed"]


def test_top_prints_na_for_a_workload_with_no_cpu_reading(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """I15 and I16: a workload none of whose processes has a CPU reading prints n/a, not 0.00."""
    lines = run_top(tmp_path, monkeypatch, cpu_read=False).stdout.splitlines()
    header, rows = lines[0], {line.split()[0]: line for line in lines[1:]}
    cores = header.index("cores") + len("cores")  # the column is right-aligned under its name
    assert rows["restricted"][:cores].split()[-1] == "n/a"
    assert float(rows["unattributed"][:cores].split()[-1]) == pytest.approx(0.25)


def test_top_json_prints_null_for_a_workload_with_no_cpu_reading(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    printed = json.loads(run_top(tmp_path, monkeypatch, "--json", cpu_read=False).stdout)
    by_name = {row["workload"]: row for row in printed}
    assert (by_name["restricted"]["cpu_s"], by_name["restricted"]["cpu_missing"]) == (None, 2)
    assert by_name["unattributed"]["cpu_s"] == pytest.approx(0.5)
