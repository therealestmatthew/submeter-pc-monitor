"""Settings: one validated, immutable object built from layered sources.

Precedence, lowest to highest: built-in default, submeter.toml,
SUBMETER_* environment variables, command-line
overrides. Every value remembers which layer it came from, which is what
`submeter config show --effective` prints.

Out-of-range values are refused with the allowed range in the message. Nothing
is clamped, and unknown keys are errors, so a typo cannot silently do nothing.
Every duration, size, rate and fraction setting that version 1 uses has a finite
range. The settings version 1 does not use are kept, marked unused, and get no
new range (I57).
"""

from __future__ import annotations

import math
import re
import tomllib
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Annotated, Any, Final, Literal, get_args

from pydantic import (
    AfterValidator,
    BeforeValidator,
    ConfigDict,
    Field,
    ValidationError,
    field_validator,
    model_validator,
)

from submeter.core.models import Confidence, Record, Severity
from submeter.core.names import WorkloadPattern
from submeter.core.units import (
    Duration,
    duration_range,
    format_size,
    fraction_range,
    parse_duration,
    parse_percent,
    parse_rate,
    parse_size,
)

ENV_PREFIX = "SUBMETER_"


def number_range(low: float, high: float) -> Callable[[float], float]:
    """Build a validator that refuses a plain number outside low..high and says so."""

    def check(value: float) -> float:
        if not low <= value <= high:
            raise ValueError(f"{value:g} is outside the allowed range, {low:g} to {high:g}")
        return value

    return check


def size_range(low: str | int, high: str | int) -> Callable[[int], int]:
    """Build a validator that refuses a size outside low..high, named as the setting writes it."""
    lowest, highest = parse_size(low), parse_size(high)

    def check(value: int) -> int:
        if not lowest <= value <= highest:
            shown = format_size(value)
            raise ValueError(f"{shown} is outside the allowed range, {low} to {high}")
        return value

    return check


def rate_range(low: str, high: str) -> Callable[[float], float]:
    """Build a validator that refuses a rate outside low..high, showing the value per hour."""
    lowest, highest = parse_rate(low), parse_rate(high)

    def check(value: float) -> float:
        if not lowest <= value <= highest:
            # format_size rounds, which NaN and infinity cannot do, so show those as they are.
            per_hour = value * 3600
            shown = f"{format_size(per_hour) if math.isfinite(per_hour) else per_hour}/h"
            raise ValueError(f"{shown} is outside the allowed range, {low} to {high}")
        return value

    return check


ActiveInterval = Annotated[
    float, BeforeValidator(parse_duration), AfterValidator(duration_range("250ms", "10s"))
]
IdleInterval = Annotated[
    float, BeforeValidator(parse_duration), AfterValidator(duration_range("1s", "60s"))
]
IdleAfter = Annotated[
    float, BeforeValidator(parse_duration), AfterValidator(duration_range("10s", "10m"))
]
SlowInterval = Annotated[
    float, BeforeValidator(parse_duration), AfterValidator(duration_range("1s", "60s"))
]
GpuInterval = Annotated[
    float, BeforeValidator(parse_duration), AfterValidator(duration_range("1s", "30s"))
]
UssInterval = Annotated[
    float, BeforeValidator(parse_duration), AfterValidator(duration_range("10s", "5m"))
]
KeyframeInterval = Annotated[
    float, BeforeValidator(parse_duration), AfterValidator(duration_range("1m", "1h"))
]
OverheadShare = Annotated[
    float, BeforeValidator(parse_percent), AfterValidator(fraction_range("0.5%", "10%"))
]
# The seven bounds of B7 (the owner, 2026-12-01). Each bound itself is allowed.
RawRetention = Annotated[
    float, BeforeValidator(parse_duration), AfterValidator(duration_range("24h", "30d"))
]
DiskBudget = Annotated[int, BeforeValidator(parse_size), AfterValidator(size_range("100MB", "1TB"))]
ChangeMemory = Annotated[int, BeforeValidator(parse_size), AfterValidator(size_range(0, "1GB"))]
LeakDuration = Annotated[
    float, BeforeValidator(parse_duration), AfterValidator(duration_range("10m", "24h"))
]
LeakSlope = Annotated[
    float, BeforeValidator(parse_rate), AfterValidator(rate_range("1MB/h", "10GB/h"))
]
VerdictWindow = Annotated[
    float, BeforeValidator(parse_duration), AfterValidator(duration_range("1m", "1h"))
]
AlertCooldown = Annotated[
    float, BeforeValidator(parse_duration), AfterValidator(duration_range("1m", "24h"))
]
UnattributedShare = Annotated[
    float, BeforeValidator(parse_percent), AfterValidator(fraction_range("0%", "100%"))
]


class OverheadLimit(Record):
    idle: OverheadShare = 0.01
    active: OverheadShare = 0.03


class Sampling(Record):
    mode: Literal["adaptive", "fixed"] = "adaptive"
    active_interval: ActiveInterval = 2.0
    idle_interval: IdleInterval = 5.0
    idle_after: IdleAfter = 60.0
    uss_interval: UssInterval = 30.0
    uss_top_n: Annotated[int, AfterValidator(number_range(0, 200))] = 25
    gpu_interval: GpuInterval = 2.0
    thermal_interval: SlowInterval = 5.0  # not used in version 1; its range came before I57
    network_interval: SlowInterval = 5.0  # not used in version 1; its range came before I57
    on_battery_multiplier: Annotated[float, AfterValidator(number_range(1, 10))] = 2.0
    overhead_limit: OverheadLimit = OverheadLimit()


class Retention(Record):
    raw: RawRetention = 48 * 3600.0
    # Not used in version 1, which deletes no history rows (Q15), so it has no range.
    executables: Duration = 365 * 86400.0


class Backups(Record):
    keep: Annotated[int, AfterValidator(number_range(1, 30))] = 3


class ChangeThreshold(Record):
    cpu_points: Annotated[float, AfterValidator(number_range(0, 100))] = 0.5
    memory: ChangeMemory = 8 * 1024**2


class Storage(Record):
    disk_budget: DiskBudget = 2 * 1024**3
    keyframe_interval: KeyframeInterval = 600.0
    change_threshold: ChangeThreshold = ChangeThreshold()
    retention: Retention = Retention()
    backups: Backups = Backups()


class Leak(Record):
    min_duration: LeakDuration = 2 * 3600.0
    min_slope: LeakSlope = 50 * 1024**2 / 3600.0


class SlowGrowth(Record):
    """Not used in version 1, which has no slow-growth check, so no range (I57)."""

    window: Duration = 7 * 86400.0


class Baseline(Record):
    """Not used in version 1, which has no baseline anomaly check, so no range (I57)."""

    learning_period: Duration = 7 * 86400.0
    window: Duration = 14 * 86400.0
    sensitivity: float = Field(default=4.0, gt=0.0)


class Analysis(Record):
    leak: Leak = Leak()
    slow_growth: SlowGrowth = SlowGrowth()
    baseline: Baseline = Baseline()


class Threshold(Record):
    """One verdict signal's on value and, on the far side of it, its off value.

    A signal that has turned on stays on until it is back past its off value. None stands
    for a value `docs/07-analysis.md` leaves to phase 4 (I50). A threshold written in a
    settings file replaces both values of its default, so give both.
    """

    on: float | None = None
    off: float | None = None


class Thresholds(Record):
    """The verdict thresholds, one named field per row of `docs/07-analysis.md`.

    Shares are fractions, so 85% is 0.85. Any other name is refused.
    """

    run_queue: Threshold = Threshold(on=1.0)
    cpu_time: Threshold = Threshold(on=0.85, off=0.80)
    commit: Threshold = Threshold(on=0.85, off=0.82)
    disk_queue: Threshold = Threshold()
    disk_latency: Threshold = Threshold()
    gpu_engine: Threshold = Threshold(on=0.90)
    frequency: Threshold = Threshold(on=0.80)


class Verdict(Record):
    window: VerdictWindow = 300.0
    min_confidence: Confidence = Confidence.MODERATE
    thresholds: Thresholds = Thresholds()


AlertMetric = Literal[
    "cpu_cores",
    "memory_bytes",
    "processes",
    "io_bytes_per_s",
    "commit_fraction",
    "throttled",
    "overhead_fraction",
]
ALERT_METRICS: Final[tuple[str, ...]] = get_args(AlertMetric)
# The metrics that apply to one workload only. Every other metric applies to any workload.
METRIC_WORKLOAD: Final[Mapping[str, str]] = {
    "commit_fraction": "machine",
    "throttled": "machine",
    "overhead_fraction": "submeter",
}


class AlertRule(Record):
    """A threshold on one metric of one workload pattern. Fields, not a sentence to parse."""

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)

    name: str
    workload: WorkloadPattern = "*"
    metric: AlertMetric
    above: float | None = None
    below: float | None = None
    duration: Duration = Field(default=0.0, alias="for")
    severity: Severity = Severity.WARNING

    @model_validator(mode="before")
    @classmethod
    def _known_metric(cls, data: Any) -> Any:
        if isinstance(data, Mapping) and "metric" in data and data["metric"] not in ALERT_METRICS:
            raise ValueError(
                f"alert rule {data.get('name', '')!r}: metric {data['metric']!r} is not one of "
                + ", ".join(ALERT_METRICS)
            )
        return data

    @model_validator(mode="after")
    def _one_bound(self) -> AlertRule:
        if (self.above is None) == (self.below is None):
            raise ValueError("give exactly one of 'above' or 'below'")
        return self

    @model_validator(mode="after")
    def _metric_applies(self) -> AlertRule:
        only = METRIC_WORKLOAD.get(self.metric)
        if only is not None and self.workload != only:
            raise ValueError(
                f"alert rule {self.name!r}: metric {self.metric!r} applies only to the "
                f"workload {only!r}, not {self.workload!r}"
            )
        return self


class Alerts(Record):
    """Alert settings.

    `rules` holds the user's own rules. Built-in rules come with the alerts component.
    """

    cooldown: AlertCooldown = 900.0
    quiet_hours: str | None = None  # not used in version 1, so not validated (I57, I68)
    channels: tuple[Literal["dashboard", "desktop"], ...] = ("dashboard", "desktop")
    rules: tuple[AlertRule, ...] = ()


class Attribution(Record):
    rules_file: str = "rules.toml"
    inherit_from_parent: bool = True
    unattributed_alert: UnattributedShare = 0.10
    max_workload_names: int = Field(default=200, ge=1)


class Privacy(Record):
    redaction: Literal["scrub", "exe_only"] = "exe_only"
    redact_patterns: tuple[str, ...] = ()

    @field_validator("redact_patterns")
    @classmethod
    def _compiles(cls, patterns: tuple[str, ...]) -> tuple[str, ...]:
        for pattern in patterns:
            try:
                re.compile(pattern)
            except re.error as error:
                raise ValueError(f"redact pattern {pattern!r} is not valid: {error}") from error
        return patterns


class Providers(Record):
    """Which providers may run. An empty list means all of them."""

    enabled: tuple[str, ...] = ()


class Api(Record):
    """Not used in version 1, which has no API or MCP server (I57)."""

    port: Annotated[int, AfterValidator(number_range(1024, 65535))] = 8787
    mcp_enabled: bool = False


class Ui(Record):
    """Not used in version 1 (I57)."""

    units: Literal["GiB", "GB"] = "GiB"
    default_range: Duration = 3600.0


class Settings(Record):
    sampling: Sampling = Sampling()
    storage: Storage = Storage()
    analysis: Analysis = Analysis()
    verdict: Verdict = Verdict()
    alerts: Alerts = Alerts()
    attribution: Attribution = Attribution()
    privacy: Privacy = Privacy()
    providers: Providers = Providers()
    api: Api = Api()
    ui: Ui = Ui()


class ConfigError(ValueError):
    """Raised with one readable line per problem, each naming the setting at fault."""

    def __init__(self, problems: list[str]) -> None:
        super().__init__("; ".join(problems))
        self.problems = problems


@dataclass(frozen=True, slots=True)
class LoadedSettings:
    settings: Settings
    sources: dict[str, str]

    def effective(self) -> list[tuple[str, str, str]]:
        """Every setting as (dotted key, value, source), sorted by key."""
        values = _flatten(self.settings.model_dump(mode="json", by_alias=True))
        return [
            (key, str(value), self.sources.get(key, "default"))
            for key, value in sorted(values.items())
        ]


def _flatten(tree: Mapping[str, Any], prefix: str = "") -> dict[str, Any]:
    flat: dict[str, Any] = {}
    for key, value in tree.items():
        dotted = f"{prefix}{key}"
        if isinstance(value, Mapping) and value:
            flat.update(_flatten(value, dotted + "."))
        else:
            flat[dotted] = value
    return flat


def _merge(base: dict[str, Any], layer: Mapping[str, Any]) -> dict[str, Any]:
    merged = dict(base)
    for key, value in layer.items():
        current = merged.get(key)
        if isinstance(current, dict) and isinstance(value, Mapping):
            merged[key] = _merge(current, value)
        else:
            merged[key] = dict(value) if isinstance(value, Mapping) else value
    return merged


def _from_environment(env: Mapping[str, str]) -> dict[str, Any]:
    """SUBMETER_SAMPLING__ACTIVE_INTERVAL=2s becomes {"sampling": {"active_interval": "2s"}}."""
    tree: dict[str, Any] = {}
    for name, value in env.items():
        if not name.startswith(ENV_PREFIX) or "__" not in name:
            continue
        *parents, leaf = name[len(ENV_PREFIX) :].lower().split("__")
        node = tree
        for part in parents:
            node = node.setdefault(part, {})
        node[leaf] = value
    return tree


def load_settings(
    path: Path | None = None,
    *,
    env: Mapping[str, str] | None = None,
    overrides: Mapping[str, Any] | None = None,
) -> LoadedSettings:
    """Build settings from every layer and record where each value came from."""
    layers: list[tuple[str, Mapping[str, Any]]] = []
    if path is not None:
        try:
            with path.open("rb") as handle:
                document = tomllib.load(handle)
        except tomllib.TOMLDecodeError as error:
            raise ConfigError([f"{path}: {error}"]) from error
        layers.append(("file", document))
    if env:
        layers.append(("env", _from_environment(env)))
    if overrides:
        layers.append(("flag", overrides))

    merged: dict[str, Any] = {}
    sources: dict[str, str] = {}
    for name, layer in layers:
        merged = _merge(merged, layer)
        sources.update(dict.fromkeys(_flatten(layer), name))
    try:
        settings = Settings.model_validate(merged)
    except ValidationError as error:
        problems = []
        for issue in error.errors():
            where = ".".join(str(part) for part in issue["loc"])
            problems.append(f"{where}: {issue['msg'].removeprefix('Value error, ')}")
        raise ConfigError(problems) from error
    return LoadedSettings(settings=settings, sources=sources)
