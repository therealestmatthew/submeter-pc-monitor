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


def watched(at: float, cpu: float) -> Snapshot:
    """Two processes whose I/O cannot be read, Restricted, and one whose I/O can."""
    me = os.getpid()
    return snap(
        at,
        [
            proc(me + 1, cpu, exe="locked", restricted=True, cmdline=None),
            proc(me + 2, cpu, exe="locked", restricted=True, cmdline=None),
            proc(me + 3, cpu, exe="tool", io_read_bytes=int(at), io_write_bytes=0),
        ],
    )


def run_top(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *options: str) -> Result:
    snapshots: Iterator[Snapshot] = iter([watched(1000.0, 1.0), watched(1002.0, 1.5)])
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
