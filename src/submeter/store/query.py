"""Choose which tier answers a question, and say so.

A window is answered from raw samples while the raw files on disk still cover
its start, and from hourly buckets otherwise. Coverage comes from the oldest
raw file left, not from the retention setting, because the disk budget can
delete raw days sooner. If the answer would hold more points than a chart can
use, the tier's rows are merged into wider steps. Every answer carries the tier
and resolution it came from, so a chart can state them and never mixes tiers
without saying so.
"""

from __future__ import annotations

import math

from submeter.core.models import Record, Tier

_HOUR_S = 3600.0


class TierChoice(Record):
    tier: Tier
    step_s: float
    reason: str


def choose_tier(
    *,
    start: float,
    end: float,
    now: float,
    raw_covered_from: float,
    raw_interval_s: float = 1.0,
    max_points: int = 2000,
) -> TierChoice:
    """raw_covered_from is the first tick of the oldest raw file left on disk (inf if none)."""
    if end <= start:
        raise ValueError("the window must end after it starts")
    if start >= raw_covered_from:
        tier, width, reason = Tier.RAW, raw_interval_s, "raw data on disk covers the window"
    else:
        tier, width, reason = Tier.HOUR, _HOUR_S, "window starts before the raw data on disk"
    span = end - start
    if span / width <= max_points:
        return TierChoice(tier=tier, step_s=width, reason=reason)
    step = width * math.ceil(span / width / max_points)
    reason += f"; {tier.value} rows merged to stay under {max_points} points"
    return TierChoice(tier=tier, step_s=step, reason=reason)
