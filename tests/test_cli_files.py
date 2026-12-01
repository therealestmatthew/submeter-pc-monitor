"""A settings or rules file the user names is refused when it cannot be used.

docs/08-configuration.md:116: missing, undecodable or invalid gives exit code 2 and
one line per problem. Run with: uv run pytest tests/test_cli_files.py
"""

from __future__ import annotations

from pathlib import Path

import pytest
from typer.testing import CliRunner, Result

from submeter.cli import app

COMMANDS = {
    "config_show": ["config", "show", "--file"],
    "config_check": ["config", "check"],
    "top_rules": ["top", "--seconds", "0.2", "--rules"],
}

# The settings case "invalid" has two values out of range; the rules case two bad values.
SETTINGS = {
    "valid": "[sampling]\nuss_top_n = 5\n",
    "toml_syntax": "[sampling\nuss_top_n = 5\n",
    "invalid": "[sampling]\nuss_top_n = 999\n\n[storage.backups]\nkeep = 0\n",
}
RULES = {
    "valid": '[[rule]]\nworkload = "ide"\nexe = ["code"]\n',
    "toml_syntax": '[[rule]\nworkload = "ide"\n',
    "invalid": (
        '[[rule]]\nworkload = "ide"\nexe = ["code"]\npriority = "high"\n\n'
        '[[rule]]\nworkload = "browser"\nexe = ["firefox"]\ninclude_children = "maybe"\n'
    ),
}
EXPECTED_LINES = {"missing": 1, "utf16": 1, "toml_syntax": 1, "invalid": 2}


@pytest.fixture
def runner(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> CliRunner:
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("SUBMETER_HOME", str(home))
    return CliRunner()


def _write_case(folder: Path, command: str, case: str) -> Path:
    texts = RULES if command == "top_rules" else SETTINGS
    path = folder / f"{command}-{case}.toml"
    if case == "missing":
        return path
    if case == "utf16":
        path.write_bytes(texts["valid"].encode("utf-16"))
    else:
        path.write_text(texts[case], encoding="utf-8")
    return path


def _no_traceback(result: Result) -> bool:
    uncaught = result.exception is not None and not isinstance(result.exception, SystemExit)
    return not uncaught and "Traceback" not in result.output


@pytest.mark.parametrize("case", list(EXPECTED_LINES))
@pytest.mark.parametrize("command", list(COMMANDS))
def test_a_named_file_that_cannot_be_used_exits_2(
    runner: CliRunner, tmp_path: Path, command: str, case: str
) -> None:
    path = _write_case(tmp_path, command, case)
    result = runner.invoke(app, [*COMMANDS[command], str(path)])
    errors = [line for line in result.stderr.splitlines() if line.startswith("error: ")]
    assert _no_traceback(result), result.output
    assert result.exit_code == 2, result.output
    assert len(errors) == EXPECTED_LINES[case], result.stderr


def test_an_absent_default_file_stays_silent(runner: CliRunner) -> None:
    result = runner.invoke(app, ["config", "show"])
    assert result.exit_code == 0, result.output
    assert not any(line.startswith("error:") for line in result.output.splitlines())
