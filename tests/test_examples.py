"""Tests for the example files under examples/: each one loads as the product reads it (I70)."""

from __future__ import annotations

from pathlib import Path

from submeter.attribution.rules import RuleSet
from submeter.core.config import load_settings

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


def test_the_example_settings_file_loads_with_load_settings() -> None:
    """I70. Mutant caught: an example settings file that no longer loads."""
    loaded = load_settings(EXAMPLES / "submeter.toml", env={})
    assert loaded.settings.attribution.rules_file == "rules.toml"
    assert loaded.sources["sampling.active_interval"] == "file"


def test_the_example_rules_file_loads_with_ruleset_load() -> None:
    """I70. Mutant caught: an example rules file that no longer loads. The rules file the
    example settings name is the one beside them."""
    rules = RuleSet.load(EXAMPLES / "rules.toml")
    assert rules.rule, "the example rules file holds no rule"
    ordered = [rule.priority for rule in rules.ordered()]
    assert ordered == sorted(ordered, reverse=True)
    settings = load_settings(EXAMPLES / "submeter.toml", env={}).settings
    assert (EXAMPLES / settings.attribution.rules_file).is_file()
