"""Tests for scripts/platform_check.py: its checks still run against the interfaces they call.

mypy does not check scripts/, so a change to an interface the script calls would otherwise be
found only when someone runs it on Windows.
"""

from __future__ import annotations

import importlib.util
import time
from pathlib import Path
from types import ModuleType, SimpleNamespace

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "platform_check.py"


def load_script() -> ModuleType:
    spec = importlib.util.spec_from_file_location("platform_check", SCRIPT)
    assert spec is not None and spec.loader is not None
    script = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(script)
    return script


def test_platform_check_runs_without_an_exception(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    script = load_script()
    sleep = time.sleep  # the reconciliation's 5 s wait, cut to half a second
    stand_in = SimpleNamespace(perf_counter=time.perf_counter, sleep=lambda s: sleep(min(s, 0.5)))
    monkeypatch.setattr(script, "time", stand_in)
    script.check_provider()
    script.check_reconciliation()
    script.check_sqlite(tmp_path)
    details = {name: detail for name, _, detail in script.results}
    assert set(details) == {
        "process reading",
        "cost of one full snapshot",
        "process CPU within busy time",
        "raw file on disk",
    }
    # I42 (b): a process with no readable start time has no key, so the check names how many
    assert "without a readable start time" in details["process CPU within busy time"]
