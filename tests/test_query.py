"""Tests for the choice of tier and step for a window of history."""

from __future__ import annotations

from builders import DAY0, HOUR

from submeter.core.models import Tier
from submeter.store.query import TierChoice, choose_tier


def tier(start: float) -> TierChoice:
    return choose_tier(start=start, end=DAY0, now=DAY0, raw_covered_from=DAY0 - 48 * 3600.0)


def test_tier_choice_follows_retention_and_point_budget() -> None:
    assert tier(DAY0 - 300).tier is Tier.RAW
    six_hours = tier(DAY0 - 6 * 3600)  # raw merged to wider steps: 21 600 s / 2000 points
    assert (six_hours.tier, six_hours.step_s) == (Tier.RAW, 11.0) and "merged" in six_hours.reason
    assert tier(DAY0 - 7 * 86400).tier is Tier.HOUR
    year = tier(DAY0 - 365 * 86400)
    assert year.tier is Tier.HOUR and year.step_s == 5 * 3600 and "merged" in year.reason


def test_choose_tier_answers_raw_or_hour() -> None:
    """R145, R139: raw while the raw files on disk cover the window's start, else hourly."""
    covered_from = DAY0 - 30 * HOUR
    for start in (DAY0 - 600, DAY0 - 29 * HOUR, covered_from):
        choice = choose_tier(start=start, end=start + 300, now=DAY0, raw_covered_from=covered_from)
        assert (choice.tier, choice.step_s) == (Tier.RAW, 1.0), start
    for start in (covered_from - 1, DAY0 - 40 * HOUR, DAY0 - 30 * 24 * HOUR):
        choice = choose_tier(start=start, end=start + 300, now=DAY0, raw_covered_from=covered_from)
        assert (choice.tier, choice.step_s) == (Tier.HOUR, 3600.0), start
    nothing_on_disk = choose_tier(
        start=DAY0 - 600, end=DAY0, now=DAY0, raw_covered_from=float("inf")
    )
    assert nothing_on_disk.tier is Tier.HOUR


def test_a_window_of_max_points_steps_is_not_merged_and_one_step_more_is() -> None:
    """R110, choose_tier. Mutants caught: a window of exactly max_points steps merged; the
    merged step rounded down, which leaves more points than max_points.

    Each merged step is a whole number of the tier's own steps.
    """
    covered_from = DAY0 - 30 * HOUR

    def choice(span: float, max_points: int = 2000) -> TierChoice:
        return choose_tier(
            start=DAY0 - span,
            end=DAY0,
            now=DAY0,
            raw_covered_from=covered_from,
            max_points=max_points,
        )

    exact = choice(2000)
    assert (exact.tier, exact.step_s, "merged" in exact.reason) == (Tier.RAW, 1.0, False)
    over = choice(2001)
    assert (over.tier, over.step_s, "merged" in over.reason) == (Tier.RAW, 2.0, True)
    for span, max_points in ((2999, 1000), (7 * HOUR, 2000), (20 * HOUR, 500)):
        merged = choice(span, max_points)
        assert span / merged.step_s <= max_points < span / (merged.step_s - 1), (span, max_points)
