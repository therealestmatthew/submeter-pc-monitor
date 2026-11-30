"""What more than one command module uses: the shared options and the file loaders.

Every settings or rules file goes through `load_settings_file` or `load_rules_file`.
A file the user names that is missing, is not UTF-8 or does not validate is refused
with exit code 2 and one `error: ` line per problem (docs/08-configuration.md:116).
A default file that does not exist is read as no file, silently.
"""

from __future__ import annotations

import os
import tomllib
from collections.abc import Sequence
from pathlib import Path
from typing import Annotated, NoReturn

import typer
from pydantic import ValidationError

from submeter.attribution.rules import RuleSet
from submeter.core.config import ConfigError, LoadedSettings, load_settings
from submeter.store.files import FileMap

JsonFlag = Annotated[bool, typer.Option("--json", help="Print JSON instead of a table.")]
FileOption = Annotated[
    Path | None, typer.Option(help="Settings file. Defaults to the standard one.")
]


def _refuse(problems: Sequence[str]) -> NoReturn:
    for problem in problems:
        typer.echo(f"error: {problem}", err=True)
    raise typer.Exit(2)


def _readable(named: Path | None, default: Path) -> Path | None:
    """The file to read, or None for an absent default. Refuses a file that cannot be read."""
    if named is None and not default.exists():
        return None
    path = named if named is not None else default
    try:
        path.read_bytes().decode("utf-8")
    except FileNotFoundError:
        _refuse([f"{path}: no such file"])
    except UnicodeDecodeError as error:
        _refuse([f"{path}: not UTF-8 (byte {error.object[error.start]:#04x} at {error.start})"])
    except OSError as error:
        _refuse([f"{path}: cannot be read: {error.strerror or error}"])
    return path


def load_settings_file(file: Path | None, *, with_env: bool = True) -> LoadedSettings:
    """Settings from `file`, or from the standard file when none is named."""
    path = _readable(file, FileMap.discover().settings_file)
    try:
        return load_settings(path, env=os.environ if with_env else None)
    except ConfigError as error:
        _refuse(error.problems)


def load_rules_file(file: Path | None) -> RuleSet:
    """Rules from `file`, or from the standard rules file when none is named."""
    path = _readable(file, FileMap.discover().rules_file)
    if path is None:
        return RuleSet()
    try:
        return RuleSet.load(path)
    except tomllib.TOMLDecodeError as error:
        _refuse([f"{path}: {error}"])
    except ValidationError as error:
        problems = []
        for issue in error.errors():
            where = ".".join(str(part) for part in issue["loc"]) or "rules"
            problems.append(f"{path}: {where}: {issue['msg'].removeprefix('Value error, ')}")
        _refuse(problems)
