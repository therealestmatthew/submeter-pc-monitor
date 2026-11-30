"""Tests for the settings: what a settings file may contain and how it is loaded."""

from __future__ import annotations

import inspect
from pathlib import Path

import pytest
from pydantic import ValidationError
from typer.testing import CliRunner

from submeter.attribution.rules import Rule
from submeter.cli import app
from submeter.collector import sampler
from submeter.core.config import AlertRule, ConfigError, Settings, load_settings


def test_config_layers_and_sources(tmp_path: Path) -> None:
    file = tmp_path / "submeter.toml"
    file.write_text(
        '[sampling]\nactive_interval = "2s"\n[storage]\ndisk_budget = "1GB"\n'
        '[[alerts.rules]]\nname = "busy"\nmetric = "cpu_cores"\nabove = 12\nfor = "5m"\n'
    )
    loaded = load_settings(
        file,
        env={"SUBMETER_SAMPLING__IDLE_AFTER": "30s", "SUBMETER_HOME": "/x"},
    )
    sampling = loaded.settings.sampling
    assert (sampling.active_interval, sampling.idle_after) == (
        2.0,
        30.0,
    )
    assert loaded.settings.alerts.rules[0].duration == 300
    assert loaded.sources["sampling.active_interval"] == "file"
    assert loaded.sources["sampling.idle_after"] == "env"
    assert dict((key, source) for key, _, source in loaded.effective())["api.port"] == "default"


def test_config_refuses_bad_values(tmp_path: Path) -> None:
    file = tmp_path / "bad.toml"
    file.write_text('[sampling]\nactive_interval = "20s"\ncolour = "blue"\n')
    with pytest.raises(ConfigError) as caught:
        load_settings(file)
    text = " | ".join(caught.value.problems)
    assert "sampling.active_interval: 20s is outside the allowed range, 250ms to 10s" in text
    assert "sampling.colour" in text
    with pytest.raises(ConfigError) as caught:
        load_settings(env={}, overrides={"sampling": {"gpu_interval": "45s"}})
    assert "outside the allowed range, 1s to 30s" in caught.value.problems[0]


# ---- R149: no profiles -----------------------------------------------------------------------
def test_profiles_are_removed(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    file = tmp_path / "submeter.toml"
    file.write_text('[profile.laptop]\nsampling.active_interval = "2s"\n')
    with pytest.raises(ConfigError) as caught:
        load_settings(file)
    assert any(problem.startswith("profile:") for problem in caught.value.problems)
    assert "profile" not in inspect.signature(load_settings).parameters
    monkeypatch.setenv("SUBMETER_HOME", str(tmp_path / "home"))
    shown = CliRunner().invoke(app, ["config", "show", "--profile", "x"])
    assert shown.exit_code == 2 and "No such option" in shown.output


# ---- R142: no hot and cold sets --------------------------------------------------------------
def test_hot_and_cold_sets_are_removed(tmp_path: Path) -> None:
    file = tmp_path / "submeter.toml"
    file.write_text('[sampling]\ncold_interval = "10s"\nhot_cpu_threshold = "0.5%"\n')
    with pytest.raises(ConfigError) as caught:
        load_settings(file)
    text = " | ".join(caught.value.problems)
    assert "sampling.cold_interval" in text and "sampling.hot_cpu_threshold" in text
    assert Settings().sampling.active_interval == 2.0
    assert not hasattr(sampler, "hot_keys")


# ---- R145: no minute tier --------------------------------------------------------------------
def test_retention_minute_is_refused(tmp_path: Path) -> None:
    file = tmp_path / "submeter.toml"
    file.write_text('[storage.retention]\nminute = "30d"\n')
    with pytest.raises(ConfigError) as caught:
        load_settings(file)
    assert any(problem.startswith("storage.retention.minute:") for problem in caught.value.problems)


# ---- R106: workload names --------------------------------------------------------------------
def test_workload_names_are_checked() -> None:
    for name in ("system", "<b>x</b>", "../x"):
        with pytest.raises(ValidationError, match="workload"):
            Rule(workload=name, exe=("x.exe",))
    for pattern in ("build*", "machine"):
        assert AlertRule(name="a", workload=pattern, metric="cpu_cores", above=1).workload
