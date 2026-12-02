"""submeter top: watch the machine for a moment and total it by workload."""

from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Annotated

import typer

from submeter.attribution.rules import Attributor, aggregate
from submeter.cli._common import JsonFlag, load_rules_file
from submeter.collector.sampler import Sampler
from submeter.core.units import format_size
from submeter.providers.psutil_provider import PsutilProvider


def top(
    seconds: Annotated[float, typer.Option(min=0.2, max=60.0, help="How long to watch.")] = 2.0,
    rules: Annotated[Path | None, typer.Option(help="A rules.toml to use.")] = None,
    as_json: JsonFlag = False,
) -> None:
    """Watch the machine for a moment and total it by workload."""
    rule_set = load_rules_file(rules)
    provider, sampler = PsutilProvider(read_cwd=rule_set.needs_cwd), Sampler()
    sampler.ingest(provider.snapshot())
    time.sleep(seconds)
    batch = sampler.ingest(provider.snapshot())
    if batch is None:
        raise typer.Exit(1)
    assignment = Attributor(rule_set, self_pids={os.getpid()}).assign(batch.processes)
    workloads = aggregate(batch, assignment)
    if as_json:  # an unavailable figure is null
        typer.echo(json.dumps([workload.model_dump(mode="json") for workload in workloads]))
        return
    typer.echo(
        f"{'workload':<22}{'source':<10}{'cores':>8}{'memory':>12}{'read':>12}{'written':>12}"
        f"{'procs':>7}"
    )
    for workload in workloads:
        cores = _cores(workload.cpu_s, batch.interval_s)
        memory, read, written = (
            _size(workload.memory_bytes),
            _size(workload.io_read_bytes),
            _size(workload.io_write_bytes),
        )
        typer.echo(
            f"{workload.workload:<22}{workload.source.value:<10}{cores:>8}{memory:>12}"
            f"{read:>12}{written:>12}{workload.processes:>7}"
        )


def _cores(cpu_s: float | None, interval_s: float) -> str:
    """Cores in use to print, or n/a when no process gave a CPU reading: never 0 (I15, I16)."""
    return "n/a" if cpu_s is None else f"{cpu_s / interval_s:.2f}"


def _size(size: int | None) -> str:
    """A size to print, or n/a when no process could give it: unavailable is never 0."""
    return "n/a" if size is None else format_size(size)


def register(app: typer.Typer) -> None:
    """Add `top` to the command line."""
    app.command()(top)
