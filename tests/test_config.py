"""Tests for the settings: what a settings file may contain and how it is loaded."""

from __future__ import annotations

import enum
import functools
import inspect
from pathlib import Path

import pytest
from pydantic import ValidationError
from typer.testing import CliRunner

from submeter.attribution.rules import Rule
from submeter.cli import app
from submeter.collector import sampler
from submeter.core.config import AlertRule, ConfigError, Settings, load_settings
from submeter.core.units import parse_duration, parse_percent, parse_rate, parse_size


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


def test_a_flag_beats_the_environment_which_beats_the_file(tmp_path: Path) -> None:
    """R110, config precedence. Mutants caught: a command-line override losing to the
    environment; the layers applied in reverse, so the file beats the environment."""
    file = tmp_path / "submeter.toml"
    file.write_text('[sampling]\nidle_after = "30s"\nidle_interval = "10s"\n')
    env = {"SUBMETER_SAMPLING__IDLE_AFTER": "40s", "SUBMETER_SAMPLING__IDLE_INTERVAL": "20s"}
    flag = {"sampling": {"idle_after": "50s"}}
    loaded = load_settings(file, env=env, overrides=flag)
    sampling = loaded.settings.sampling
    assert (sampling.idle_after, sampling.idle_interval) == (50.0, 20.0)
    assert (loaded.sources["sampling.idle_after"], loaded.sources["sampling.idle_interval"]) == (
        "flag",
        "env",
    )
    without_flag = load_settings(file, env=env).settings.sampling
    assert (without_flag.idle_after, without_flag.idle_interval) == (40.0, 20.0)
    file_only = load_settings(file, env={}).settings.sampling
    assert (file_only.idle_after, file_only.idle_interval) == (30.0, 10.0)


# Each default as the "Default" column of docs/08-configuration.md writes it, parsed by the
# setting's own unit. A default changed in the code and not in the table fails here.
DOCS_08_DEFAULTS: list[tuple[str, object]] = [
    ("sampling.mode", "adaptive"),
    ("sampling.active_interval", parse_duration("2s")),
    ("sampling.idle_interval", parse_duration("5s")),
    ("sampling.idle_after", parse_duration("60s")),
    ("sampling.uss_interval", parse_duration("30s")),
    ("sampling.uss_top_n", 25),
    ("sampling.gpu_interval", parse_duration("2s")),
    ("sampling.thermal_interval", parse_duration("5s")),
    ("sampling.network_interval", parse_duration("5s")),
    ("sampling.on_battery_multiplier", 2.0),
    ("sampling.overhead_limit.idle", parse_percent("1%")),
    ("sampling.overhead_limit.active", parse_percent("3%")),
    ("storage.retention.raw", parse_duration("48h")),
    ("storage.retention.executables", parse_duration("1y")),
    ("storage.disk_budget", parse_size("2GB")),
    ("storage.change_threshold.cpu_points", 0.5),
    ("storage.change_threshold.memory", parse_size("8MB")),
    ("storage.keyframe_interval", parse_duration("10m")),
    ("storage.backups.keep", 3),
    ("analysis.leak.min_duration", parse_duration("2h")),
    ("analysis.leak.min_slope", parse_rate("50MB/h")),
    ("analysis.slow_growth.window", parse_duration("7d")),
    ("analysis.baseline.learning_period", parse_duration("7d")),
    ("analysis.baseline.window", parse_duration("14d")),
    ("analysis.baseline.sensitivity", 4.0),
    ("verdict.window", parse_duration("5m")),
    ("verdict.min_confidence", "moderate"),
    ("alerts.cooldown", parse_duration("15m")),
    ("alerts.quiet_hours", None),
    ("alerts.channels", ("dashboard", "desktop")),
    ("attribution.rules_file", "rules.toml"),
    ("attribution.inherit_from_parent", True),
    ("attribution.unattributed_alert", parse_percent("10%")),
    ("attribution.max_workload_names", 200),
    ("privacy.redaction", "exe_only"),
    ("privacy.redact_patterns", ()),
    ("providers.enabled", ()),
    ("api.port", 8787),
    ("api.mcp_enabled", False),
    ("ui.units", "GiB"),
    ("ui.default_range", parse_duration("1h")),
]


def test_every_default_is_the_one_docs_08_gives() -> None:
    """R110, the docs/08 defaults. Mutant caught: a default changed (idle_after 61s,
    retention.raw 72h, keyframe_interval 5m). The ranges are checked, bound by bound, by
    test_each_bounded_setting_just_outside_its_bound_is_refused below."""
    loaded = load_settings(env={})
    found = {
        dotted: functools.reduce(getattr, dotted.split("."), loaded.settings)
        for dotted, _ in DOCS_08_DEFAULTS
    }
    assert {
        dotted: value.value if isinstance(value, enum.Enum) else value
        for dotted, value in found.items()
    } == dict(DOCS_08_DEFAULTS)
    assert {source for _, _, source in loaded.effective()} == {"default"}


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


# ---- R111, R84, I50, I57, I68, B7: settings validation ------------------------------------------
EXAMPLE_SETTINGS = Path(__file__).resolve().parent.parent / "examples" / "submeter.toml"
ALERT_METRICS = (
    "cpu_cores",
    "memory_bytes",
    "processes",
    "io_bytes_per_s",
    "commit_fraction",
    "throttled",
    "overhead_fraction",
)


def _problems(tmp_path: Path, text: str) -> list[str]:
    """Load a settings file that must be refused and return its problem lines."""
    file = tmp_path / "submeter.toml"
    file.write_text(text)
    with pytest.raises(ConfigError) as caught:
        load_settings(file)
    return caught.value.problems


def test_a_misspelt_threshold_name_is_refused(tmp_path: Path) -> None:
    problems = _problems(tmp_path, "[verdict.thresholds]\ncpu_tim = 0.9\n")
    assert any("cpu_tim" in problem for problem in problems), problems


def test_an_alert_metric_outside_the_seven_is_refused(tmp_path: Path) -> None:
    problems = _problems(
        tmp_path,
        '[[alerts.rules]]\nname = "hot cpu"\nworkload = "browser"\n'
        'metric = "cpu_percent"\nabove = 50\n',
    )
    text = " | ".join(problems)
    assert "hot cpu" in text and "cpu_percent" in text, problems
    for metric in ALERT_METRICS:
        assert metric in text, (metric, problems)


@pytest.mark.parametrize(
    ("metric", "workload", "applies_to"),
    [
        pytest.param("commit_fraction", "agent:*", "machine", id="commit_fraction-agent:*"),
        pytest.param("throttled", "agent:*", "machine", id="throttled-agent:*"),
        pytest.param("overhead_fraction", "machine", "submeter", id="overhead_fraction-machine"),
    ],
)
def test_a_metric_on_a_workload_it_does_not_apply_to_is_refused(
    tmp_path: Path, metric: str, workload: str, applies_to: str
) -> None:
    problems = _problems(
        tmp_path,
        f'[[alerts.rules]]\nname = "wrong place"\nworkload = "{workload}"\n'
        f'metric = "{metric}"\nabove = 0.5\n',
    )
    text = " | ".join(problems)
    assert "wrong place" in text and metric in text, problems
    assert f"'{applies_to}'" in text, problems


def test_retention_raw_under_24h_is_refused_with_the_range(tmp_path: Path) -> None:
    problems = _problems(tmp_path, '[storage.retention]\nraw = "23h"\n')
    assert any(
        problem.startswith("storage.retention.raw:") and "24h to 30d" in problem
        for problem in problems
    ), problems


# One row per setting with a finite range: the dotted setting, the range as the message
# gives it, the value just below the low bound, the low bound, the high bound and the value
# just above it. The seven bounds of B7 are marked; retention.executables has none (Q15).
BOUNDED_SETTINGS: list[tuple[str, str, object, object, object, object]] = [
    ("sampling.active_interval", "250ms to 10s", "249ms", "250ms", "10s", "10001ms"),
    ("sampling.idle_interval", "1s to 60s", "999ms", "1s", "60s", "61s"),
    ("sampling.idle_after", "10s to 10m", "9s", "10s", "10m", "601s"),
    ("sampling.uss_interval", "10s to 5m", "9s", "10s", "5m", "301s"),
    ("sampling.uss_top_n", "0 to 200", -1, 0, 200, 201),
    ("sampling.gpu_interval", "1s to 30s", "999ms", "1s", "30s", "31s"),
    ("sampling.thermal_interval", "1s to 60s", "999ms", "1s", "60s", "61s"),
    ("sampling.network_interval", "1s to 60s", "999ms", "1s", "60s", "61s"),
    ("sampling.on_battery_multiplier", "1 to 10", 0.9, 1, 10, 10.1),
    ("sampling.overhead_limit.idle", "0.5% to 10%", "0.4%", "0.5%", "10%", "10.1%"),
    ("sampling.overhead_limit.active", "0.5% to 10%", "0.4%", "0.5%", "10%", "10.1%"),
    ("storage.disk_budget", "100MB to 1TB", "99MB", "100MB", "1TB", "1025GB"),  # B7
    ("storage.keyframe_interval", "1m to 1h", "59s", "1m", "1h", "61m"),
    ("storage.change_threshold.cpu_points", "0 to 100", -0.1, 0, 100, 100.1),
    ("storage.change_threshold.memory", "0 to 1GB", -1, 0, "1GB", "1025MB"),  # B7
    ("storage.retention.raw", "24h to 30d", "23h", "24h", "30d", "31d"),  # B7
    ("storage.backups.keep", "1 to 30", 0, 1, 30, 31),
    ("analysis.leak.min_duration", "10m to 24h", "9m", "10m", "24h", "25h"),  # B7
    ("analysis.leak.min_slope", "1MB/h to 10GB/h", "1023KB/h", "1MB/h", "10GB/h", "11GB/h"),  # B7
    ("verdict.window", "1m to 1h", "59s", "1m", "1h", "61m"),  # B7
    ("alerts.cooldown", "1m to 24h", "59s", "1m", "24h", "25h"),  # B7
    ("attribution.unattributed_alert", "0% to 100%", -0.01, "0%", "100%", "101%"),
    ("api.port", "1024 to 65535", 1023, 1024, 65535, 65536),
]
BOUND_CASES = [
    pytest.param(setting, allowed, outside, at, id=f"{setting}-{side}")
    for setting, allowed, below, low, high, above in BOUNDED_SETTINGS
    for side, outside, at in (("low", below, low), ("high", above, high))
]


def _nested(dotted: str, value: object) -> dict[str, object]:
    """{"a": {"b": value}} for "a.b"."""
    *parents, leaf = dotted.split(".")
    tree: dict[str, object] = {leaf: value}
    for part in reversed(parents):
        tree = {part: tree}
    return tree


@pytest.mark.parametrize(("setting", "allowed", "outside", "at"), BOUND_CASES)
def test_each_bounded_setting_just_outside_its_bound_is_refused(
    setting: str, allowed: str, outside: object, at: object
) -> None:
    with pytest.raises(ConfigError) as caught:
        load_settings(overrides=_nested(setting, outside))
    problems = caught.value.problems
    assert any(
        problem.startswith(f"{setting}:") and f"allowed range, {allowed}" in problem
        for problem in problems
    ), problems
    load_settings(overrides=_nested(setting, at))


# The bounded settings held as floats: NaN reaches their range check, which must refuse it
# with the range. A NaN for an integer setting (a count, a port or a size in bytes) is
# refused before that, as not a whole number or not a size.
INTEGER_SETTINGS = frozenset(
    {
        "sampling.uss_top_n",
        "storage.disk_budget",
        "storage.change_threshold.memory",
        "storage.backups.keep",
        "api.port",
    }
)
FLOAT_BOUNDED_SETTINGS = [
    pytest.param(setting, allowed, id=setting)
    for setting, allowed, *_ in BOUNDED_SETTINGS
    if setting not in INTEGER_SETTINGS
]


@pytest.mark.parametrize(("setting", "allowed"), FLOAT_BOUNDED_SETTINGS)
def test_nan_for_a_bounded_setting_is_refused_with_the_range(setting: str, allowed: str) -> None:
    with pytest.raises(ConfigError) as caught:
        load_settings(overrides=_nested(setting, float("nan")))
    problems = caught.value.problems
    assert any(
        problem.startswith(f"{setting}:") and f"allowed range, {allowed}" in problem
        for problem in problems
    ), problems


def test_the_example_settings_file_still_loads() -> None:
    load_settings(EXAMPLE_SETTINGS)
