"""The Restricted row's share of all CPU time in a saved `submeter top --json` list (R137, P0.5).

Run it from the repository root, with the saved file as its one argument:

    uv run python scripts/probes/restricted_share.py <folder>/top-norules.json

The list is what `submeter top --seconds 2 --json` prints: one row per workload, each with
`workload`, `cpu_s` and `processes`. The script prints the `restricted` row's `cpu_s` as a share
of the summed `cpu_s` of all rows, and that row's `processes`. A list with no `restricted` row
means every process could be read: share 0 with 0 processes, said so, and not an error.

A row's `cpu_s` is null when none of its processes had a CPU reading (I15, I16): its CPU is
unavailable, not 0, so no share can be computed. The share is then unavailable, the line says
how many rows have no CPU figure, a sum that would include such a row reads n/a, and the script
still exits 0. A row's `cpu_missing`, when above 0, counts the processes of a partial CPU sum:
the share is printed, marked partial with the summed `cpu_missing` of the rows (CQ-25), because a
share of a partial sum must not read as a whole one. An absent or null `cpu_missing` counts 0, so
a list saved before these fields existed prints what it printed then. A row with no `cpu_s`, or
with a `cpu_s` or `cpu_missing` that is neither a number nor null, is an error: exit 2.

The saved file may start with a line `$ <command>` and end with a line `exit=<code>`, as P0-O1
saves every output; the JSON between them is read. It reads only that file.
"""

from __future__ import annotations

import json
import re
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

RESTRICTED = "restricted"  # src/submeter/attribution/rules.py, RESTRICTED
EXIT_LINE = re.compile(r"exit=-?\d+")


@dataclass(frozen=True)
class Share:
    found: bool  # whether the list has a restricted row
    restricted_cpu_s: float | None  # None when a restricted row has no CPU figure
    total_cpu_s: float | None  # None when any row has no CPU figure
    processes: int
    # None when a row has no CPU figure, or the rows sum to 0 CPU-s: the share is unavailable
    share: float | None
    rows: int = 0
    no_cpu_rows: int = 0  # rows whose cpu_s is null
    cpu_missing: int = 0  # processes missing a CPU reading, summed over the rows


def restricted_share(rows: Sequence[Mapping[str, object]]) -> Share:
    figures = [_figure(row, "cpu_s") for row in rows]
    missing = sum(_count(row, "cpu_missing") for row in rows)
    no_cpu = figures.count(None)
    total = None if no_cpu else sum(figure for figure in figures if figure is not None)
    restricted = [row for row in rows if row.get("workload") == RESTRICTED]
    readings = [_figure(row, "cpu_s") for row in restricted]
    cpu_s = None if None in readings else sum(r for r in readings if r is not None)
    processes = sum(int(_number(row, "processes")) for row in restricted)
    counts = {"rows": len(rows), "no_cpu_rows": no_cpu, "cpu_missing": missing}
    if not restricted:
        return Share(False, 0.0, total, 0, None if no_cpu else 0.0, **counts)
    share = None if cpu_s is None or total is None or total <= 0 else cpu_s / total
    return Share(True, cpu_s, total, processes, share, **counts)


def describe(found: Share) -> str:
    if found.no_cpu_rows:
        share = f"unavailable (no CPU figure in {found.no_cpu_rows} of {found.rows} rows)"
    elif found.share is None:
        share = "unavailable (the rows sum to 0 CPU-s)"
    else:
        share = f"{found.share:.4f}" if found.found else "0"
        if found.cpu_missing > 0:
            noun = "process" if found.cpu_missing == 1 else "processes"
            share += f" (partial: {found.cpu_missing} {noun} missing a CPU reading)"
    total = _seconds(found.total_cpu_s)
    if not found.found:
        if not found.no_cpu_rows and not found.cpu_missing:
            return (
                f"no restricted row: every process could be read. share 0 of {total} "
                "CPU-s, 0 processes"
            )
        return f"no restricted row: share {share} of {total} CPU-s, 0 processes"
    return (
        f"restricted: {_seconds(found.restricted_cpu_s)} of {total} CPU-s, "
        f"share {share}, {found.processes} processes"
    )


def _seconds(cpu_s: float | None) -> str:
    """CPU seconds to print, or n/a when a row in the sum has no CPU figure."""
    return "n/a" if cpu_s is None else f"{cpu_s:.2f}"


def parse_saved(text: str) -> list[dict[str, object]]:
    """The JSON list in a saved output, without its `$ <command>` and `exit=<code>` lines."""
    lines = text.strip().splitlines()
    if lines and lines[0].startswith("$ "):
        lines = lines[1:]
    if lines and EXIT_LINE.fullmatch(lines[-1].strip()):
        lines = lines[:-1]
    try:
        found = json.loads("\n".join(lines))
    except json.JSONDecodeError:
        found = _list_line(lines)  # a line uv wrote to standard error may precede the list
    if not isinstance(found, list) or not all(isinstance(row, dict) for row in found):
        raise ValueError("the file does not hold a JSON list of rows")
    return found


def read_saved(path: Path) -> list[dict[str, object]]:
    data = path.read_bytes()
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):  # a bare > in Windows PowerShell 5.1
        return parse_saved(data.decode("utf-16"))
    return parse_saved(data.decode("utf-8-sig"))  # Out-File -Encoding utf8 writes a BOM


def _list_line(lines: Sequence[str]) -> object:
    for line in lines:
        if line.lstrip().startswith("["):
            try:
                return json.loads(line)
            except json.JSONDecodeError:
                continue
    raise ValueError("no line of the file holds a JSON list")


def _number(row: Mapping[str, object], key: str) -> float:
    value = row.get(key)
    if isinstance(value, bool) or not isinstance(value, int | float):
        raise ValueError(f"row {row.get('workload')!r} has no number under {key!r}")
    return float(value)


def _figure(row: Mapping[str, object], key: str) -> float | None:
    """A figure that may be unavailable: null is None, never 0; an absent key is an error."""
    if key in row and row[key] is None:
        return None
    return _number(row, key)


def _count(row: Mapping[str, object], key: str) -> int:
    """A missing-process count: absent or null counts 0, as in a list saved before it existed."""
    if row.get(key) is None:
        return 0
    return int(_number(row, key))


def main(argv: Sequence[str]) -> int:
    if len(argv) != 1:
        print("usage: restricted_share.py <saved top --json file>")
        return 2
    try:
        rows = read_saved(Path(argv[0]))
        found = restricted_share(rows)
    except (OSError, UnicodeDecodeError, ValueError) as error:
        print(f"error: {error}")
        return 2
    print(f"{len(rows)} rows")
    print(describe(found))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
