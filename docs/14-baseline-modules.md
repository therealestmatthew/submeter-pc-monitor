# Baseline modules

> Submeter build brief · Part 3, the build · [Index](README.md)

Sixteen Python modules that form the platform-neutral core of Submeter, with the project file and their tests. This is working code, written and run for this brief: 2,625 lines in the modules and 62 tests. They start twelve of the 22 components in the build list. Each entry says what the module does, why it exists, what it provides, what it imports and what imports it.

In this package the files are already in place at the paths shown, 35 files in all: the 20 described here, the 8 test files the review's code fixes added, and 7 empty `__init__.py` files, one in each package folder.

## What was checked, and what was not

- Ruff reports nothing. mypy in strict mode reports no issues in 34 files, checked as Linux and again as Windows. All 62 tests run on Python 3.13: 61 pass and 1 is a strict expected failure, R61's recorded breach in tests/test_attribution.py. The original 20 also passed on 3.12, before the package required 3.13.
- Everything ran on Linux. `submeter top` took two snapshots of live processes and printed totals by workload.
- This package was unpacked into an empty folder, where `uv sync`, Ruff, mypy and the tests all passed.
- Nothing ran on Windows, so expect small fixes there. The one-instance lock was redesigned so that its lock file is never written, and its Windows calls are tested against a stand-in, but Windows itself has not answered them. Private-bytes memory in the psutil provider has never run. [`reference/windows-priorities.md`](reference/windows-priorities.md) lists what to check first, and `scripts/platform_check.py` checks it.
- The sample `submeter.toml` and `rules.toml` in `examples/` load through these modules without error.

## How they fit together

```mermaid
flowchart TD
    subgraph l3["COMMAND LINE AND PROGRAMS"]
        direction TB
        cli["cli"]
        programs["programs<br/>collector · server · launcher<br/>not written yet"]
    end
    subgraph l2["COLLECT, ATTRIBUTE, STORE, ANALYSE"]
        direction TB
        sampler["collector.sampler"]
        rules["attribution.rules"]
        growth["analysis.growth"]
        files["store.files"]
        raw["store.raw"]
        rollup["store.rollup"]
        query["store.query"]
    end
    subgraph l1["PRIVACY AND PROVIDERS"]
        direction TB
        redact["privacy.redact"]
        base["providers.base"]
        psutil["providers.psutil_provider"]
    end
    subgraph l0["CORE"]
        direction TB
        units["core.units"]
        models["core.models"]
        histogram["core.histogram"]
        config["core.config"]
        names["core.names"]
    end
    l3 -->|imports| l2
    l2 --> l1
    l1 --> l0
```

*Figure:* Imports point only downward. A module may import from its own package or from a lower layer, and `tests/test_layers.py` fails if one does otherwise, relative imports included. That rule is what lets the collector be replaced later without touching the rest. The running loops of the three programs live in the layer-3 package `programs`, beside `cli`: `programs.collector`, `programs.server` and `programs.launcher`, each wiring together the libraries below it. No program imports another, and `tests/test_layers.py` checks that too. Collector, attribution, store and analysis stay libraries that do not import one another.

The table gives the same links module by module. "Nothing yet" means the caller is built in a later phase, and until then only the tests call that module.

| Module | Lines | Imports | Imported by |
| --- | --- | --- | --- |
| [`core.units`](../src/submeter/core/units.py) | 140 | nothing in the package | cli, core.config |
| [`core.models`](../src/submeter/core/models.py) | 307 | nothing in the package | analysis.growth, attribution.rules, collector.sampler, core.config, providers.base, providers.psutil_provider, store.query, store.raw, store.rollup |
| [`core.histogram`](../src/submeter/core/histogram.py) | 97 | nothing in the package | store.rollup |
| [`core.config`](../src/submeter/core/config.py) | 453 | core.models, core.names, core.units | cli |
| [`core.names`](../src/submeter/core/names.py) | 31 | nothing in the package | attribution.rules, core.config |
| [`privacy.redact`](../src/submeter/privacy/redact.py) | 94 | nothing in the package | store.raw |
| [`providers.base`](../src/submeter/providers/base.py) | 36 | core.models | cli |
| [`providers.psutil_provider`](../src/submeter/providers/psutil_provider.py) | 308 | core.models | cli, store.files |
| [`collector.sampler`](../src/submeter/collector/sampler.py) | 175 | core.models | cli |
| [`attribution.rules`](../src/submeter/attribution/rules.py) | 343 | core.models, core.names | cli |
| [`store.files`](../src/submeter/store/files.py) | 296 | providers.psutil_provider | cli, store.raw |
| [`store.raw`](../src/submeter/store/raw.py) | 368 | core.models, privacy.redact, store.files | nothing yet |
| [`store.rollup`](../src/submeter/store/rollup.py) | 246 | core.histogram, core.models | nothing yet |
| [`store.query`](../src/submeter/store/query.py) | 48 | core.models | nothing yet |
| [`analysis.growth`](../src/submeter/analysis/growth.py) | 109 | core.models | nothing yet |
| [`cli`](../src/submeter/cli/__init__.py) | 296 in 6 modules | attribution.rules, collector.sampler, core.config, core.units, providers.base, providers.psutil_provider, store.files | entry point |

## How to check them

- Run the checks in `AGENTS.md`: `uv sync`, then `uv run ruff check`, `uv run ruff format --check`, `uv run mypy src tests`, the same mypy run with `--platform win32` and with `--platform linux`, and `uv run pytest`. The count grows with every task, so compare with the CI run of the commit you are on. At the end of wave P0-W6a (commit `2f8a241`) pytest collects 327 tests. On Linux 323 pass and 4 are skipped; on Windows 324 pass and 3 are skipped; none is an expected failure. The skips differ: on Linux the four Windows-only tests (the Job Object probe, the summary screen's folder-list test, the CreateTime read and the bulk snapshot's smoke run); on Windows the two POSIX-only tests in tests/test_files.py and tests/test_growth.py and the Linux-only wall-clock test in tests/test_attribution.py.
- The execution prompt, run from 20 to 23 November 2026, told its session that this baseline exists, and the plan it wrote, [`PLAN.md`](PLAN.md), starts from it: phase P0 repairs it and every later phase builds on it (plan choice C9). The build starts from [`prompts/02-orchestration-prompt.md`](../prompts/02-orchestration-prompt.md).

## Not in the baseline, and why

- The Windows bulk snapshot and the Job Object launcher. They call Windows APIs and must be written and tested on Windows.
- The Linux /proc reader and cgroup accounting. They come after version 1, behind the same provider protocol. Version 1 runs Linux polled through the psutil provider.
- The writer for the history file, the detectors that call the growth arithmetic, the server and the report. Each depends on decisions made in its own phase.

## Module by module

### `pyproject.toml`

50 lines · [open the file](../pyproject.toml)

Declares the package, its three runtime dependencies, the submeter command, and the Ruff, mypy and pytest settings from the brief.

- **Why it exists:** So that uv sync and uv run pytest work from the first commit, and every later module is checked the same way.
- **Worth knowing:**
  - Source lives under src/submeter, and tests import it through the pytest pythonpath setting.
  - mypy runs in strict mode with the Pydantic plugin. Ruff uses a 100-character line and skips Markdown files, so `ruff format` never rewrites the brief.
  - Requires Python 3.13 or newer, because from 3.13 `time.monotonic()` on Windows resolves 1 microsecond instead of 15.6 ms. The build backend is hatchling.
- **Builds toward:** Project file

### `src/submeter/__init__.py`

3 lines · [open the file](../src/submeter/__init__.py)

Names the package and holds the version string.

- **Why it exists:** The command line reads the version from here, so it is stated once.
- **Worth knowing:**
  - Three lines. Each package folder also needs an empty `__init__.py`, which this package includes.
- **Builds toward:** Package marker
- **Provides:** `__version__`

### `src/submeter/core/units.py`

140 lines · [open the file](../src/submeter/core/units.py)

Converts "250ms", "48h", "2GB", "50MB/h" and "1%" into seconds, bytes, bytes per second and fractions, and back again.

- **Why it exists:** Settings are written for people and code needs numbers. Doing the conversion in one place gives every malformed value the same error message.
- **Worth knowing:**
  - Sizes are binary: 1 GB is 1024 cubed bytes.
  - "forever" becomes infinity, which retention settings use.
  - `duration_range` and `fraction_range` build validators that refuse a value outside a range and name the range in the message.
  - Duration, Size, Fraction and Rate are the types that Pydantic fields use.
- **Builds toward:** Supports component 02, core.config
- **Provides:** `FOREVER`, `parse_duration`, `parse_size`, `parse_percent`, `parse_rate`, `format_duration`, `format_size`, `duration_range`, `fraction_range`, `Duration`, `Size`, `Fraction`, `Rate`
- **Imports:** pydantic
- **Imported by:** [`cli`](../src/submeter/cli/__init__.py), [`core.config`](../src/submeter/core/config.py)

### `src/submeter/core/models.py`

307 lines · [open the file](../src/submeter/core/models.py)

The frozen records passed between layers: counters, samples, workload totals, buckets, findings and capabilities.

- **Why it exists:** These classes are the contract between the collector, the server and the command line. Frozen and strict, so a record cannot be altered after it is made or carry a misspelt field.
- **Worth knowing:**
  - A process is identified by ProcessKey, pid plus the platform's integer start stamp. On Linux that is the clock ticks from boot to the start, field 22 of /proc/PID/stat, read with the Snapshot's boot_id. On Windows it is CreateTime, the FILETIME integer of 100 ns units since 1601. A process whose start time cannot be read has no key; it appears only in the Snapshot's start_unread_processes count (I42 (b)).
  - ProcessCounters.cpu_s is float or None. None means the read was refused or failed, never a stand-in 0 (R57).
  - Snapshot carries boot_id (Linux; None on Windows), start_unread_processes, and started_per_s with started_origin_s. The last two place a start stamp on the interval clock at started_origin_s + started / started_per_s. On Linux the origin is 0, because the ticks and CLOCK_BOOTTIME both count from boot. On Windows CreateTime is wall-clock time, so the origin is where 1601 falls on the interval clock as the snapshot read it, and a wall-clock step moves it (CQ-11, a known limit). started_per_s None means the stamps cannot be placed. SampleBatch carries boot_id too, for the raw file.
  - ProcessCounters holds running totals as a provider read them. ProcessSample holds what happened in one interval.
  - Both carry exe, the executable's file name where it can be read, and name, the process name, apart.
  - ProcessCounters has an optional children_cpu_s, for the Linux child time of children a process has reaped. No provider fills it yet.
  - Bucket carries everything needed to merge buckets exactly: sums, extremes, a time-weighted mean, two histograms, covered seconds, capacity in core-seconds, and the shortest and longest interval it contains.
  - GroupTotals holds what the kernel counted for one tagged group over one interval: CPU time, I/O (None when the group cannot report it) and process count.
  - The two memory units are separate fields. memory_bytes holds the growth unit read every tick; memory_total_unit_bytes holds the unit for workload totals, USS (PSS on Linux), with memory_total_unit_read_at on process records and memory_total_unit_age_s on workload samples and buckets.
  - Pydantic leaves the refused input out of a record's validation error, and the repr of a process record leaves out its command line and working folder, so neither can carry them into a log. A validator's own message can still name a settings value, as the redact-pattern and workload-name checks do.
  - No behaviour lives here.
  - Every catalogue field version 1 collects is on the records, optional, with None meaning unavailable (R112). The gap flag on WorkloadSample is the only new field with a non-None default (False). Per-core figures are tuples indexed by logical processor (alias PerCore); figures per GPU engine type or per adapter are tuples of (name, value) pairs sorted by name (ByEngine, ByAdapter), because a frozen record holds no dict.
  - SystemCounters: cpu_busy_s (existing, per core, cumulative), cpu_idle_s, cpu_interrupt_s, cpu_dpc_s: PerCore | None (cumulative); cpu_frequency_mhz, cpu_base_frequency_mhz: PerCore | None; commit_used_bytes, commit_limit_bytes: int | None; page_reads, page_writes: int | None (cumulative operations); disk_queue_length: float | None; disk_latency_s: float | None (mean time per transfer); run_queue: int | None; on_battery: bool | None; gpu_engine_busy_s: ByEngine | None (cumulative busy seconds); vram_used_bytes, vram_total_bytes: ByAdapter | None.
  - ProcessCounters and ProcessSample: handles: int | None; system_process: bool | None (the kernel's own work); memory_total_unit_bytes: int | None; memory_total_unit_read_at: float | None (wall clock); gpu_engine_busy_s: ByEngine | None (cumulative on counters, the interval's seconds on samples).
  - SampleBatch: cpu_busy_per_core_s: PerCore | None beside the machine total cpu_busy_s: float, which stays (C4); awake_s: float | None; capped_deltas: int | None; start_unread_processes: int | None; clock_step: bool | None; expected_interval_s: float | None.
  - ProcessSample.cpu_s is float or None (I16). The sampler gives None when the process's current CPU reading is None.
  - WorkloadSample: cpu_s, memory_bytes (the growth unit), io_read_bytes and io_write_bytes are float or int | None, each still required. Each is the sum over the processes that gave a reading, and None when none did, never 0 (I15). gap: bool = False; awake_s: float | None; memory_total_unit_bytes: int | None; memory_total_unit_age_s: float | None (age of the oldest reading in that sum); gpu_engine_busy_s: ByEngine | None; cpu_missing, io_missing, memory_missing, gpu_missing: int | None. A missing count is the number of processes with no reading of that figure, so the sum is partial when it is above 0; memory_missing counts the total unit. No epoch: the server assigns epochs, and the raw SCHEMA_VERSION stays 1 (I9).
  - Bucket: cpu_s is float | None, with cpu_missing: int | None, the sum of the samples' missing-CPU counts; io_read_bytes and io_write_bytes are int | None, with io_missing: int | None, the sum of the samples' missing-process counts. memory_min, memory_max and memory_last are int | None, and memory_mean is float | None. They cover the samples that have a growth-unit reading, and are None when none has one. awake_s: float | None; memory_total_unit_max: int | None; memory_total_unit_mean: float | None; memory_total_unit_age_s: float | None; gpu_engine_percent_max, gpu_engine_percent_mean: ByEngine | None. The rollup does not fill the total-unit and GPU fields yet.
  - GroupTotals: processes_started, processes_active: int | None; peak_commit_bytes: int | None, never current memory and never added to it.
  - Availability has OPAQUE, for a process that holds work it does not show, such as the WSL2 VM.
  - No provider fills the new fields yet. The sampler copies handles, system_process, memory_total_unit_bytes and memory_total_unit_read_at from ProcessCounters to ProcessSample as read, and None stays None. It leaves ProcessSample.gpu_engine_busy_s None, unavailable. On ProcessCounters that field is a cumulative counter, and on ProcessSample it is the interval's busy seconds, so a copy would put a counter where an interval's figure belongs. P5-W2-T2 turns it into a per-engine delta at the GPU cadence (PD-006).
  - Tier has two members, RAW and HOUR (R145).
- **Builds toward:** Component 01, core.models
- **Provides:** `Record`, `Availability`, `AccountingSource`, `Severity`, `Confidence`, `Tier`, `Capability`, `ProcessKey`, `ProcessCounters`, `SystemCounters`, `Snapshot`, `ProcessSample`, `SampleBatch`, `WorkloadSample`, `Bucket`, `Finding`, `GroupTotals`, `PerCore`, `ByEngine`, `ByAdapter`
- **Imports:** pydantic
- **Imported by:** [`analysis.growth`](../src/submeter/analysis/growth.py), [`attribution.rules`](../src/submeter/attribution/rules.py), [`collector.sampler`](../src/submeter/collector/sampler.py), [`core.config`](../src/submeter/core/config.py), [`providers.base`](../src/submeter/providers/base.py), [`providers.psutil_provider`](../src/submeter/providers/psutil_provider.py), [`store.query`](../src/submeter/store/query.py), [`store.raw`](../src/submeter/store/raw.py), [`store.rollup`](../src/submeter/store/rollup.py)

### `src/submeter/core/histogram.py`

97 lines · [open the file](../src/submeter/core/histogram.py)

A 64-bin histogram that merges by adding bins and returns percentiles.

- **Why it exists:** A percentile of percentiles is not a percentile. Keeping a histogram in every bucket is what makes a weekly 95th percentile valid (finding R27).
- **Worth knowing:**
  - Two scales are defined: cores from 0.01 to 256, and memory from 16 MiB to 256 GiB.
  - A reported percentile is within one bin of the true value, a factor of about 1.17. The test checks that bound. The factor holds only inside the scale: a value below the low edge reads as somewhere between 0 and the low edge, and a value at or above the high edge reads as the high edge.
  - The 100th percentile is the upper edge of the highest bin that holds any time. With float weights the running sum can fall short of the total, so a percentile that the walk through the bins never reaches also returns that edge, not the top of the scale.
  - Weights are seconds, so the histogram is time-weighted.
  - merge can check only the bin count, and both scales have the same count. Keeping cores and memory histograms apart is the caller's job.
- **Builds toward:** Part of component 10, store.rollup
- **Provides:** `Scale`, `CORES`, `MEMORY`, `empty`, `add`, `merge`, `percentile`
- **Imports:** standard library only
- **Imported by:** [`store.rollup`](../src/submeter/store/rollup.py)

### `src/submeter/core/config.py`

453 lines · [open the file](../src/submeter/core/config.py)

Builds one immutable Settings object from defaults, submeter.toml, environment variables and overrides, and records where each value came from.

- **Why it exists:** The rule that values are refused and never clamped, and the config show --effective command, both need a single validated source of truth.
- **Worth knowing:**
  - Every default in the tables of `docs/08-configuration.md`, and every range in its sampling table and its other-settings table, is checked by this module. A value outside a range is refused with the whole allowed range in the error, for example "storage.retention.raw: 23h is outside the allowed range, 24h to 30d". Nothing is clamped. `number_range`, `size_range` and `rate_range` build the validators for plain numbers, sizes and rates. `duration_range` and `fraction_range` come from core.units.
  - The seven bounds the owner chose on 2026-12-01 (B7) are ranges here: retention.raw 24h to 30d, disk_budget 100MB to 1TB, change_threshold.memory 0 to 1GB, leak.min_duration 10m to 24h, leak.min_slope 1MB/h to 10GB/h, verdict.window 1m to 1h and alerts.cooldown 1m to 24h. unattributed_alert is 0% to 100%. A float setting with a range refuses NaN, and the error gives the range. An integer setting refuses NaN as not a whole number or not a size. The settings version 1 does not use have no new range (I57): retention.executables (Q15), slow_growth, baseline, quiet_hours, channels, api and ui. The thermal and network intervals and api.port keep the ranges they already had.
  - Retention holds raw and executables only; storage.retention.minute is refused as an unknown key (R145).
  - Unknown keys are errors, so a typo cannot silently do nothing. `verdict.thresholds` is a `Thresholds` model with one named field per row of the verdict settings table in `docs/07-analysis.md` (run_queue, cpu_time, commit, disk_queue, disk_latency, gpu_engine and frequency). Each field is a `Threshold` with an `on` and an `off` value. A value that docs/07 leaves to phase 4 is None (I50). A threshold written in a file replaces both of its default values.
  - Alert rules are structured fields. The TOML key "for" maps to the field duration. A rule's metric is the Literal `AlertMetric` of the seven ids in docs/08 (`ALERT_METRICS`). commit_fraction and throttled are allowed only on the workload machine, and overhead_fraction only on submeter (`METRIC_WORKLOAD`). A refused rule is named in the error, together with the allowed metrics or workload.
  - Each of `privacy.redact_patterns` must compile as a regular expression. A bad one is refused, and the error names it.
  - Environment variables look like `SUBMETER_SAMPLING__ACTIVE_INTERVAL`.
  - The sample `submeter.toml` in `examples/` loads through this module without error.
  - Not here yet: the three built-in alert rules. The rules list holds only your own.
- **Builds toward:** Component 02, core.config
- **Provides:** `ENV_PREFIX`, `number_range`, `size_range`, `rate_range`, `ActiveInterval`, `IdleInterval`, `IdleAfter`, `SlowInterval`, `GpuInterval`, `UssInterval`, `KeyframeInterval`, `OverheadShare`, `RawRetention`, `DiskBudget`, `ChangeMemory`, `LeakDuration`, `LeakSlope`, `VerdictWindow`, `AlertCooldown`, `UnattributedShare`, `OverheadLimit`, `Sampling`, `Retention`, `Backups`, `ChangeThreshold`, `Storage`, `Leak`, `SlowGrowth`, `Baseline`, `Analysis`, `Threshold`, `Thresholds`, `Verdict`, `AlertMetric`, `ALERT_METRICS`, `METRIC_WORKLOAD`, `AlertRule`, `Alerts`, `Attribution`, `Privacy`, `Providers`, `Api`, `Ui`, `Settings`, `ConfigError`, `LoadedSettings`, `load_settings`
- **Imports:** [`core.models`](../src/submeter/core/models.py), [`core.names`](../src/submeter/core/names.py), [`core.units`](../src/submeter/core/units.py), pydantic
- **Imported by:** [`cli`](../src/submeter/cli/__init__.py)

### `src/submeter/core/names.py`

31 lines · [open the file](../src/submeter/core/names.py)

Checks workload names, and keeps the names Submeter assigns for Submeter alone.

- **Why it exists:** A rule that names a workload "system" would merge your processes into the System row and the reconciliation's system term, and a name ends up in run files and group names (finding R106).
- **Worth knowing:**
  - A workload name is 1 to 64 characters of a-z, 0-9 and `. _ : -`, starting with a letter or digit. `agent:refactor` and `opaque:wsl` fit. Markup and paths do not.
  - system, restricted, unattributed, submeter and machine are reserved. A rule that claims one is refused.
  - An alert rule's workload pattern may also use `*`, and may name a reserved workload, because an alert reads a workload and does not claim it.
  - `submeter run --as` is not built yet. It will use the same type.
- **Builds toward:** Supports component 02, core.config, and component 15, attribution
- **Provides:** `RESERVED`, `WorkloadName`, `WorkloadPattern`
- **Imports:** pydantic
- **Imported by:** [`attribution.rules`](../src/submeter/attribution/rules.py), [`core.config`](../src/submeter/core/config.py)

### `src/submeter/privacy/redact.py`

94 lines · [open the file](../src/submeter/privacy/redact.py)

Redacts command lines, and hides secrets in free text, before anything is stored.

- **Why it exists:** Command lines carry keys and tokens. Redacting on the way in means no later bug can expose what was never written (finding R04).
- **Worth knowing:**
  - Two modes. In `exe_only`, the default setting (`privacy.redaction`) and the default of RawFile and RawStore, only the executable name the provider read is kept, never `args[0]`, which a process can rewrite into a whole title such as "postgres: alice appdb 10.0.0.5(5432) idle". With no executable name, nothing is kept. In `scrub`, which is opt-in, the arguments are kept with secrets hidden. redact_cmdline's own mode argument defaults to scrub, so a caller that wants exe_only passes it.
  - Scrub splits an `args[0]` that holds spaces, keeps its first word as the program and scrubs the other words like any argument.
  - Scrub hides the value after a flag one of whose words names a secret, the value of a NAME=value pair whose name does, known token shapes, URL passwords, and long opaque strings of letters and digits. A 40-character commit hash is hidden as well.
  - A secret word counts wherever it ends a word of the flag or name, at `-`, `_`, `.` or the end, so `-storepass`, `--dbpassword` and `PGPASSWORD=` are hidden while `--passes`, `--tokenizer`, `--compass` and `--bypass-cache` are kept.
  - Scrub is best-effort: it hides known shapes and cannot recognise every credential. It does not hide an attached -pPASS, -u user:pass, a header such as "Authorization: Bearer ...", a command inside bash -c, --env=NAME=value or a connection string. A test records these forms. It also leaves a string that starts with `/`, which it takes for a path, a UUID, and a secret word with more letters or digits after it, such as --password2.
  - Ordinary arguments survive scrub: --max-tokens 4096, an absolute path with a long hashed folder name and a session UUID are left alone.
- **Builds toward:** Component 16, privacy.redact
- **Provides:** `REDACTED`, `Mode`, `redact_text`, `redact_cmdline`
- **Imports:** standard library only
- **Imported by:** [`store.raw`](../src/submeter/store/raw.py)

### `src/submeter/providers/base.py`

36 lines · [open the file](../src/submeter/providers/base.py)

The protocol every process provider implements, and the capability report that doctor prints.

- **Why it exists:** The sampler depends on this protocol alone, so the psutil fallback, the Windows bulk snapshot, the Linux /proc reader and a fake in a test are interchangeable.
- **Worth knowing:**
  - Providers return running totals and never rates.
  - A capability is full, partial with what is missing, or unavailable with why.
- **Builds toward:** Component 03, providers.base
- **Provides:** `ProcessProvider`, `capability_report`
- **Imports:** [`core.models`](../src/submeter/core/models.py)
- **Imported by:** [`cli`](../src/submeter/cli/__init__.py)

### `src/submeter/providers/psutil_provider.py`

308 lines · [open the file](../src/submeter/providers/psutil_provider.py)

A process provider built on psutil, so it is not tied to one operating system.

- **Why it exists:** It gives a working collector on the first day. It is the fallback and cross-check the brief requires for the Windows bulk snapshot, and in version 1 it is the process reader on Linux.
- **Worth knowing:**
  - It asks about one process at a time, which is too slow for a 1-second cadence on a busy machine. On Windows it is not the hot path. On Linux in version 1 it is, so the overhead guard will hold the intervals longer there.
  - A refused read marks the process restricted, and the process is still returned. A CPU time it cannot read, refused or failed, is None (R57). A memory read that fails is still 0 until a planned task makes memory optional. Any other failed read of I/O, the command line or the working folder leaves that field empty. A zombie is kept, because its CPU time is still readable. A process whose start time cannot be read has no key: create_time() failed, the stamp read failed, or the open was refused. It is left out and counted in the Snapshot's start_unread_processes (I42 (b)). A process that fails in any other way after its key is read is returned as a restricted record with that key and CPU None, so one process never costs the whole snapshot. Only a process that has already exited is left out uncounted.
  - On Linux, a process owned by another user keeps no command line: when its real user id differs from the collector's, the command line is not read and the process is marked restricted, so only its name is kept.
  - On Windows it skips pid 0, the System Idle Process, whose CPU time is the machine's idle time.
  - Not here yet: the System bucket. Nothing assigns SYSTEM. On Windows the provider returns the System, Registry, MemCompression and Secure System processes as ordinary processes, and on Linux it reads kernel threads as restricted processes, until a planned task marks them, on Linux by reading PF_KTHREAD from /proc/PID/stat.
  - exe is the file name of psutil's exe(), or name() when exe() cannot be read. name() is stored as name, because on Linux it is the program's own title.
  - Not here yet (finding R123, planned): reading a pid again through a fresh psutil object when psutil still lists it but reports it gone. Today, when a new process takes a pid that psutil's cache holds for an earlier process, the new one is missing from two snapshots and then credited no CPU for that time.
  - The start stamp is the platform's integer, never psutil's create_time() float (R56). On Linux it is field 22 of /proc/PID/stat, which start_ticks parses after the last ')', because the command name may hold spaces and parentheses. On Windows it is the CreateTime that GetProcessTimes returns, on a handle opened with PROCESS_QUERY_LIMITED_INFORMATION (R126). A refused open is counted, never retried with more rights. The stamp is read once for each new pid and kept while psutil's float for that pid is unchanged; create_time() is only compared with that cached float. On a system other than Linux and Windows no stamp is read, so every process is only counted there. boot_id is read once per provider. The capability note names the processes without a readable start time beside the restricted ones, so doctor shows them.
  - Memory is private bytes on Windows and resident memory elsewhere. On Windows it is read from psutil's `vms`, which is the pagefile usage, the same figure as private bytes. There is no fallback to working set. Swap is not added yet.
  - On Windows thread counts are not read, because psutil answers each with a query of the whole system, so they are None: unavailable, not zero. A process that cannot be read also gets None.
  - Disk I/O is left empty where psutil cannot read it, as on macOS.
  - Reading each working directory is off by default because of its cost.
- **Builds toward:** Fallback for component 04, and the Linux process reader in version 1 (component 05 comes after it)
- **Provides:** `PsutilProvider`, `start_ticks`, `start_stamp`, `boot_id`, `FILETIME_PER_S`, `FILETIME_UNIX_S`
- **Imports:** [`core.models`](../src/submeter/core/models.py), psutil
- **Imported by:** [`cli`](../src/submeter/cli/__init__.py), [`store.files`](../src/submeter/store/files.py)

### `src/submeter/collector/sampler.py`

175 lines · [open the file](../src/submeter/collector/sampler.py)

Subtracts consecutive snapshots to find what each process did during the interval.

- **Why it exists:** Turning totals into deltas is where CPU time could be lost or invented. One module handles first sightings, reused process ids and gaps.
- **Worth knowing:**
  - The first call returns nothing, because there is no interval yet.
  - A process born during the interval is credited all its CPU time. Born means that its start stamp, placed on the interval clock with the Snapshot's started_per_s and started_origin_s, is no earlier than 1 s before the previous snapshot's interval-clock reading. On Linux that is the boot clock, so a wall-clock step does not change the answer. Where the stamps cannot be placed, every first sighting counts as older. An older process seen for the first time is credited none.
  - A reused pid is a new process, because identity includes the start time.
  - Each snapshot carries two clocks. Intervals are measured on the one that counts suspend: CLOCK_BOOTTIME on Linux, `time.monotonic()` on Windows. The other stops during suspend, CLOCK_MONOTONIC on Linux and QueryUnbiasedInterruptTime on Windows, and is read only for the suspend test. Where it is not read, there is no suspend test.
  - An interval longer than 30 seconds, or one in which the clock that counts suspend ran more than 2 seconds ahead of the clock that does not, is a gap: deltas are zero and the batch says so.
  - Not here yet: adaptive cadence, the overhead guard, and on Linux the subtraction that stops a reaped child's CPU time and I/O being counted again in the process that reaped it. Until it is built, a Linux parent's I/O delta includes the I/O of the children it reaped. The loop that calls the sampler each tick goes in `programs.collector`.
  - The fixed 30-second rule and the zeroed deltas are wrong (finding R38), and a planned task replaces them together with R39's gap handling in the store. ingest() will take the interval expected for the tick. A tick will be a gap only past three times that interval plus the 2-second slack, or when the suspend test fires, and a gap will keep its CPU and I/O deltas. Until then any interval over 30 seconds records zero CPU for every process with a reading, and `submeter top --seconds` above 30 prints zero cores for every workload with one, and n/a for a workload with none.
  - A process whose current CPU reading is None has no CPU figure for the interval: its sample's cpu_s is None, in a gap batch too, whether it was seen before, born in the interval or older, and aggregate counts it among the members missing CPU (I16). An earlier reading of None is no baseline: the next reading is credited 0, as an older process seen for the first time is (R57). Every credited CPU delta, a first sighting's included, is capped at interval_s times the logical cores, and SampleBatch.capped_deltas counts the capped samples; a None is never capped. The batch passes on the Snapshot's start_unread_processes and boot_id. The sampler copies handles, system_process, memory_total_unit_bytes and memory_total_unit_read_at to ProcessSample and leaves gpu_engine_busy_s None (PD-006).
  - Not here yet (finding R55, planned): stamps anchored on the interval clock, and a 'clock stepped' event when the wall clock moves away from them. Today a batch is stamped with the wall clock as read, so a step back stamps a batch earlier than the one before, and nothing records the step.
- **Builds toward:** Core of component 07, collector.sampler
- **Provides:** `Sampler`
- **Imports:** [`core.models`](../src/submeter/core/models.py)
- **Imported by:** [`cli`](../src/submeter/cli/__init__.py)

### `src/submeter/attribution/rules.py`

343 lines · [open the file](../src/submeter/attribution/rules.py)

Gives every process exactly one workload, with the reason, and totals a batch by workload.

- **Why it exists:** The order of attribution and the rule that nothing is dropped are what let the parts be checked against the whole.
- **Worth knowing:**
  - Order: tagged kernel group, then Submeter itself, then rules in priority order, then inheritance from a valid parent, then Unattributed or Restricted.
  - Submeter itself is a set of pids, `self_pids`, not one pid, so that the collector, the server and the launcher's detached holders, and their children, all go to the `submeter` workload. `set_self_pids` replaces the set from the next batch, and a pid added after its process was first seen moves to `submeter`, with the move listed in `changes`.
  - A parent link counts only if the parent started no later than the child, compared on the integer start stamps. On Linux they count from boot, so a wall-clock step does not cut a child from its parent. On Windows CreateTime is wall-clock time, and a step back between the two starts still cuts the link (CQ-11, accepted as a known limit).
  - Attributor remembers each process's workload across batches and forgets it when assign() is told the process exited, so an inherited workload lasts for the life of the process. A remembered process moves only when a kernel group or a Submeter pid claims it, or when its executable or command line has changed and a rule matches it. Each move is listed in `changes`, for the caller to record as an event in the raw file.
  - Not here yet: seeding what Attributor remembers from the open raw file when the collector starts.
  - A rule may match on exe, name, cmdline, cwd and parent, the program that started the process. Every condition it gives must hold. exe and name match as glob patterns, and parent on the parent's executable file name, all ignoring case.
  - A rule's workload must be a valid workload name that is not reserved (see core.names).
  - A rule's include_children decides whether the children of a process it matches inherit its workload. A rule that omits it follows inherit_from_parent.
  - `needs_cwd` tells the caller whether any rule uses the working folder, so that folders are read only then.
  - aggregate applies one rule to every figure (I15). A figure is the sum over the workload's processes that gave a reading, and the figure's *_missing field counts those that did not. It is None when none did, never 0. aggregate sums CPU time, the growth unit, I/O, the total memory unit with the age of its oldest reading, and GPU busy seconds per engine type.
  - aggregate returns the workloads largest CPU first, and every workload whose CPU is None after every one with a figure, in their original order (CQ-24).
  - A tagged workload reports its group's CPU time, process count and I/O in place of the polled sum. I/O the group cannot report is None, not the polled sum (R61). Its memory stays the sum over the members polling saw, and the members polling did not see count as missing the total unit (I26). A tagged workload none of whose processes polling has seen has None memory.
  - source names the path that measured CPU time (I7 (a)): kernel for a tagged workload, and polled for the rest, Restricted included (R65). The missing counts mark partiality figure by figure. Restricted's memory total is None (n/a) when none of its processes has a total-unit reading.
  - The sample `rules.toml` in `examples/` loads through this module without error.
- **Builds toward:** Component 15, attribution
- **Provides:** `UNATTRIBUTED`, `RESTRICTED`, `SYSTEM`, `SELF`, `Rule`, `RuleSet`, `Attribution`, `Attributor`, `aggregate`
- **Imports:** [`core.models`](../src/submeter/core/models.py), [`core.names`](../src/submeter/core/names.py), pydantic
- **Imported by:** [`cli`](../src/submeter/cli/__init__.py)

### `src/submeter/store/files.py`

296 lines · [open the file](../src/submeter/store/files.py)

The file map: where settings, data and state live on each platform, the name of the file for a given day, which files have expired, and the lock that stops two copies running.

- **Why it exists:** No other module builds a path by hand, so the layout can change in one place (finding R30).
- **Worth knowing:**
  - `SUBMETER_HOME` moves everything under one folder. The tests use it.
  - `ensure()` makes every Submeter folder with mode 0o700, which Python 3.12.4 and later turn into an access control list for the current user and administrators on Windows, and on POSIX tightens a folder that already exists to 0700. `readable_by_others()` lists every path under the settings, data and state folders that other users can read, or returns None on Windows, where mode bits mean nothing. A test runs under umask 0022.
  - Raw files are named by UTC day.
  - A raw file expires only once its whole day ended longer ago than the retention, and only once the server's rolled-up-until mark, which the caller passes in, has passed its end, so no day goes before its hourly buckets are built.
  - The store has two tiers, raw files and the history file; there is no minute folder, minute file or disk_use() minute entry (R145).
  - An expired raw day comes with its -wal and -shm, side files first, so a pass cut short leaves the .db to find on the next one.
  - The lock file is only ever locked, never written. The holder's process id and integer start stamp go in a file beside it, NAME.pid, created 0600 before it is written. On Linux the boot id the stamp counts from follows them (I43).
  - `holder()` names a process only when a non-blocking probe finds the lock held and the live process with that pid has the recorded stamp, and on Linux the recorded boot id. A pid file left by a holder that crashed, or a pid since reused, names nobody.
  - A refused acquire() tries again every 100 ms for up to 5 seconds by default, because Windows may release a dead holder's lock some time after the holder dies. A caller that wants one try passes a wait of 0.
  - The lock was run on Linux with two real processes, and against a stand-in for the Windows locking call. How Windows itself answers has still to be run there.
- **Builds toward:** Component 08, store.files
- **Provides:** `HOME_VARIABLE`, `Program`, `utc_day`, `FileMap`, `InstanceLock`
- **Imports:** [`providers.psutil_provider`](../src/submeter/providers/psutil_provider.py)
- **Imported by:** [`cli`](../src/submeter/cli/__init__.py), [`store.raw`](../src/submeter/store/raw.py)

### `src/submeter/store/raw.py`

368 lines · [open the file](../src/submeter/store/raw.py)

Writes the daily raw file: workload totals every interval, process rows on change with keyframes, and command lines stored once.

- **Why it exists:** This is the redesigned raw store from the storage audit (findings R23, R25 and R31).
- **Worth knowing:**
  - CPU used between written rows is carried into the next row, so per-process sums stay exact. A test compares the stored sum with the true total.
  - A quiet process's CPU is held for at most 60 s: a row is also written once CPU has been pending that long. When a batch starts a new UTC hour, each process's pending CPU is first written at the previous batch's time, so no carried CPU is stamped in the wrong hour. A program crash therefore loses at most 60 s of a quiet process's CPU from process rows; workload rows lose nothing committed.
  - The day file is created 0600 before SQLite opens it, so its -wal and -shm files get the same mode.
  - A keyframe writes every live process in full. One opens each file and one follows every keyframe interval.
  - A gap is recorded in its own table, and that batch is written in full.
  - process.started and process_raw.started are INTEGER, the platform's start stamp; SCHEMA_VERSION stays 1 (I9). A batch's boot_id is kept in the meta table under boot_id. The first one written stays until P2-W3-T1 starts a second file for a different boot (C5).
  - Not here yet (finding R39, planned): a gap column on workload_raw and system_raw, returned by workload_samples(). Until then a gap batch's workload and system rows look like observed time to the roll-up.
  - Command lines are redacted here whatever the caller did, in `exe_only` mode unless scrub is chosen. A test reads the file bytes to confirm the secret is absent. When redaction keeps nothing, the process is stored with no command line, which reads as unavailable.
  - RawFile and RawStore take the extra redact patterns, compile them once, and apply them in scrub mode.
  - Text that is not valid UTF-8 is stored with backslash escapes, so an undecodable byte in a command line, an executable name, a workload name or an event detail is written as an escape such as `\udce9` and never fails the write. If a write fails anyway, the in-memory state goes back to what it was before the call, so it matches the file and the next write registers any process that the failed write had seen for the first time. A test covers both.
  - RawStore rolls over at UTC midnight and flushes pending CPU before closing a file.
  - Not here yet (finding R55, planned): RawStore never reopening a day earlier than the open file. Today a batch stamped on an earlier day, after a wall-clock step back across midnight, reopens that closed day's file.
  - journal_size_limit bounds the write-ahead log left after each checkpoint to 4 MiB. Only close() truncates it.
  - Reading goes through `open_read_only`, a read-only connection that refuses a missing file, so a reader never creates a file, takes the write lock or checkpoints the collector's log. `RawFile.workload_samples` reads through it.
  - workload_raw's cpu_s, memory_bytes, io_read_bytes and io_write_bytes columns accept NULL, which means unavailable; process_raw.cpu_s stays NOT NULL, because only the pending sum is written there. The table also holds memory_total_unit_bytes, memory_total_unit_age_s, cpu_missing, io_missing and memory_missing, and workload_samples() returns them. GPU busy seconds are not stored yet. SCHEMA_VERSION stays 1 (I9). A file written before this change keeps its old workload_raw table, and writing to it fails. A file made before P0-W6a-T1 keeps cpu_s NOT NULL, so writing a workload row with no CPU figure to it fails.
  - A process interval with no CPU reading adds nothing to the CPU carried into the next process row.
- **Builds toward:** Component 09, store.raw
- **Provides:** `SCHEMA_VERSION`, `HELD_CPU_LIMIT_S`, `open_read_only`, `RawFile`, `RawStore`
- **Imports:** [`core.models`](../src/submeter/core/models.py), [`privacy.redact`](../src/submeter/privacy/redact.py), [`store.files`](../src/submeter/store/files.py)
- **Imported by:** Nothing yet. The collector loop in `programs.collector` will, in phase 2.

### `src/submeter/store/rollup.py`

246 lines · [open the file](../src/submeter/store/rollup.py)

Folds samples into buckets, and buckets into wider buckets, keeping totals exact.

- **Why it exists:** Rollups that cannot reproduce totals were the second critical finding of the storage audit (R24).
- **Worth knowing:**
  - Counters are summed. Gauges keep minimum, maximum, time-weighted mean and last value.
  - Each bucket records covered seconds and active seconds. A sample counts as active when the workload uses at least 0.005 of one core, the accumulator's `active_share`, which no setting changes.
  - Not here yet (finding R39, planned): a gap sample, which goes whole into the bucket that holds its end, adds its sums but no covered seconds, samples, active seconds, memory weight or histogram weight, and a bucket with no covered seconds closes and merges without dividing by zero. Until then a gap's whole interval counts as covered time with zero use: after a one-hour suspend one bucket claims more covered seconds than its width and the hour passes `well_covered`.
  - Capacity is kept as core-seconds, covered seconds times logical cores, and merging sums it, so a merged percentage stays right across a change of core count. Each bucket also keeps the shortest and longest interval it contains, so a comparison across different intervals can be flagged.
  - Not here yet (findings R39 and R94, planned, I2): capacity worked out over awake seconds. Today it is covered seconds times logical cores, until the planned store task adds awake seconds.
  - A sample goes whole to the bucket that holds its end time. The raw reader selects the same half-open window, so an hour read and rolled up gives the same bucket as the whole day rolled up. A test checks it with ticks at fractional seconds.
  - An hour merged from sixty 60 s buckets equals the hour built directly from samples; roll_up and merge take any width, and query-time merges of raw rows use them (I39). A test checks the sum, the mean, the extremes and the 95th percentile.
  - Merging buckets from different series is refused.
  - Pure functions with no files. The writer for the history file is still to build.
  - A sum over samples, CPU and I/O alike, is None when no sample had the figure, and otherwise sums the samples that had it. The bucket's io_missing and cpu_missing add up the samples' missing counts. A sample with None I/O or None CPU and no count counts all its processes as missing for that figure. A sample with no CPU figure adds its covered seconds and its other figures but nothing to active seconds or the cores histogram (the owner's decision of 2026-12-02). merge keeps None the same way.
  - The memory gauges cover the samples with a growth-unit reading. merge weights each bucket's mean by the seconds in its memory histogram, so the mean stays exact when some samples had no reading.
- **Builds toward:** Component 10, store.rollup
- **Provides:** `bucket_start`, `SeriesAccumulator`, `roll_up`, `merge`, `cores_percentile`, `memory_percentile`, `well_covered`
- **Imports:** [`core.histogram`](../src/submeter/core/histogram.py), [`core.models`](../src/submeter/core/models.py)
- **Imported by:** Nothing yet. The history writer will, in phase 3.

### `src/submeter/store/query.py`

48 lines · [open the file](../src/submeter/store/query.py)

Chooses the tier and step for a time window, and explains the choice.

- **Why it exists:** Without a rule, a 7-day chart could mix raw and rolled-up data without saying so (finding R33).
- **Worth knowing:**
  - Picks raw samples while the raw data on disk covers the start of the window: the first tick of the oldest raw file left, which the caller passes in, so a raw day the disk budget has already deleted is never chosen. Otherwise it picks hourly buckets.
  - Merges the chosen tier's rows into wider steps when the answer would hold more points than a chart can use; it does not move from raw to hourly for that.
  - Returns the reason as text, for the CLI and the report's charts to show.
- **Builds toward:** Component 11, store.query
- **Provides:** `TierChoice`, `choose_tier`
- **Imports:** [`core.models`](../src/submeter/core/models.py)
- **Imported by:** Nothing yet. The server in `programs.server`, the commands that read history, and the report will. The detectors in `analysis` do not import it: the server reads each window and passes the numbers in.

### `src/submeter/analysis/growth.py`

109 lines · [open the file](../src/submeter/analysis/growth.py)

The Theil-Sen slope, the plateau test, the usual range from median and spread, and daily minimums.

- **Why it exists:** The leak check, and the baseline checks after version 1, need statistics that one spike cannot move.
- **Worth knowing:**
  - A leak is long enough, steep enough, and still climbing. Growth that stops is cleared.
  - `plateaued` compares the slope of the last third of the points with a quarter of the whole series' slope. With noise of up to 40 MB either way on each 1-minute point, the browser warm-up in [How it decides](07-analysis.md) is flagged in 18 to 34 of 60 runs, depending on the window, and a leak that grows in 2-hour steps is never flagged with a 2-hour window. Phase 4 replaces it, tuned together with the leak acceptance.
  - The slope is the median of the slopes between pairs of points, so one spike does not move it. A test confirms that with 20 points.
  - `check_growth` answers "not enough data yet" until it has 8 points spanning the minimum duration.
  - `usual_range` returns nothing until it has five values.
  - `daily_minimums` is kept for the slow-growth check, which comes after version 1 (finding R146). It takes each reading's local day from the operating system's time zone rules, with no new dependency, so days stay right across a daylight-saving change.
- **Builds toward:** Arithmetic for component 17, analysis.detectors: theil_sen, plateaued and check_growth serve the leak check; usual_range and daily_minimums are kept for the baseline-anomaly and slow-growth checks after version 1.
- **Provides:** `theil_sen`, `plateaued`, `GrowthResult`, `check_growth`, `usual_range`, `daily_minimums`
- **Imports:** [`core.models`](../src/submeter/core/models.py)
- **Imported by:** Nothing yet. The detectors will, in phase 4.

### `src/submeter/cli/`

296 lines in 6 modules · [open the package](../src/submeter/cli/__init__.py)

The command line, with the first five commands: doctor, top, config show, config check and store status.

- **Why it exists:** It proves the modules connect end to end, and it stays thin so that no logic hides in it.
- **Worth knowing:**
  - One module per command group: doctor.py, top.py, config.py and store.py. Each defines its commands and register(app). `__init__.py` builds app and calls register(app) on every module of the package whose name does not start with an underscore, in sorted order, so a new command is a new module and edits no shared file (plan choice C8). A module without register stops the import of submeter.cli with an ImportError that names it.
  - `_common.py` holds what several commands share: JsonFlag, FileOption and the file loaders load_settings_file and load_rules_file.
  - submeter top takes two snapshots, attributes the difference and prints totals by workload: cores, memory, and the bytes read and written. It prints n/a for a figure no process could give, cores included, and --json prints null for it.
  - doctor, top and store status accept --json. config show accepts --effective, which is also its default.
  - Their JSON does not use the envelope in [CLI output](03-cli-output.md) yet: doctor prints an object with a version, top a bare list, and store status an object with bytes and total. The first task of phase 1 moves every command to the envelope.
  - doctor lists any Submeter path that other users can read, or says the check is unavailable on Windows.
  - top reads working folders only when a rule matches on cwd.
  - A settings or rules file named with --file, --rules or as the argument of config check exits with code 2 and one `error: ` line per problem when it is missing, not UTF-8 (a UTF-16 file included), not valid TOML or does not validate (finding R111). A standard settings or rules file that is present goes through the same checks. One that is absent is read as no file and prints nothing. Settings validation lines are the ones load_settings writes, which give only the bound that was crossed, not the whole range.
- **Builds toward:** Start of component 12, cli
- **Provides:** `app` (`__init__`); `JsonFlag`, `FileOption`, `load_settings_file`, `load_rules_file` (`_common`); `doctor`, `register` (`doctor`); `top`, `register` (`top`); `config_app`, `config_show`, `config_check`, `register` (`config`); `store_app`, `store_status`, `register` (`store`)
- **Imports:** [`attribution.rules`](../src/submeter/attribution/rules.py), [`collector.sampler`](../src/submeter/collector/sampler.py), [`core.config`](../src/submeter/core/config.py), [`core.units`](../src/submeter/core/units.py), [`providers.base`](../src/submeter/providers/base.py), [`providers.psutil_provider`](../src/submeter/providers/psutil_provider.py), [`store.files`](../src/submeter/store/files.py), pydantic, typer. Inside the package the command modules import `_common`.
- **Imported by:** Nothing. It is the entry point behind the submeter command.

### Component test files

One test file per component (`docs/17-build-prompt.md:43`): `tests/test_models.py`, `test_units.py`, `test_config.py`, `test_histogram.py`, `test_privacy.py`, `test_psutil_provider.py`, `test_sampler.py`, `test_attribution.py`, `test_files.py`, `test_raw.py`, `test_rollup.py`, `test_query.py`, `test_growth.py`, `test_cli.py` and `tests/test_platform_check.py`. `tests/test_examples.py` loads both example files as the product reads them (I70). A test lives in the file of the component its assertions check.

- **Why it exists:** They state what each module promises, and they are how you confirm the files were copied correctly.
- **Worth knowing:**
  - Exact sums through change suppression (`test_raw.py`), exact totals through rollups (`test_rollup.py`), and the histogram error bound (`test_histogram.py`) are each tested directly.
  - The redaction tests read the database file bytes (`test_privacy.py`, `test_raw.py`).
  - `test_cli.py` runs the command line end to end.
  - Run one test with `uv run pytest tests/test_<component>.py -k NAME`.
  - `tests/test_platform_check.py` loads `scripts/platform_check.py` by path and runs its provider, reconciliation and SQLite checks in a temporary folder, with the reconciliation's wait cut to 0.5 s. A change to an interface the script calls then fails on every push; mypy does not check `scripts/`.
  - `tests/test_probe_bulk.py` loads `scripts/probes/bulk_snapshot.py` (probe 2, P0-W6-T2) by path. On both systems it checks the 64-bit layout of `SYSTEM_PROCESS_INFORMATION` and the parser, on buffers packed at the documented offsets; it also checks the prototype `Snapshot`'s start stamps through `Sampler`, the two-point figure and the trigger. It smoke-runs the probe for 3 ticks of 0.1 s through `Sampler`, `Attributor`, `aggregate` and `RawFile`: with the psutil provider on both systems, and with the bulk prototype on Windows only. A change to those interfaces that breaks the probe then fails on every push.
  - `tests/test_probe_procedure.py` reads `docs/review/ground-windows/probes-procedure.md` (P0-O2's procedure, P0-W6a-T3) as text, and `docs/PLAN.md` 6.2 step 4's `Save` block. Its seven tests fail when the procedure stops saving a file the summary screen reads under the name `docs/tasks/P0-W6a-T2.md` fixes, drifts from the plan's check-run commands, writes a file without its `$ ` and `exit=` lines or through a bare `>` in PowerShell, runs the summary screen through a file, lets the work PC reach a `git add`, `git commit`, `git push` or `git switch -c`, commits before the name replacement and the name check, or holds a line that elevates. It imports nothing from `scripts/`.
  - `scripts/mutation_check.py` (P0-W6-T1) copies the working copy to a temporary folder. It breaks one behaviour at a time there (R110's list, plus mutants for code P0 changed) and runs the whole suite on each. It prints caught or SURVIVED with the first failing test, and exits 0 only when every R110 mutant is caught. It takes about 7 to 9 minutes on Linux.
- **Builds toward:** Tests

### `tests/builders.py`

[open the file](../tests/builders.py)

The record builders and test helpers that more than one component test file uses: `proc`, `snap`, `workload`, `workload_store`, `batch`, `process`, `sample`, `names`, `fake_process` (a stand-in for `psutil.Process`), and the constants `MB`, `DAY0`, `HOUR` and `SECRET`.

- **Why it exists:** One copy of each builder, imported by the test files, instead of a copy in each file.
- **Worth knowing:** Test files import it as `from builders import ...`. There is no `conftest.py`.
  - `proc` takes a CPU time of None and an integer start stamp. `snap` sets started_per_s=1, so a stamp there is a whole second on the interval clock.
- **Builds toward:** Tests

### `tests/test_layers.py`

82 lines · [open the file](../tests/test_layers.py)

Two rules, checked from the source itself: a module may import only from its own package or from a lower layer, and no program imports another.

- **Why it exists:** This is what keeps the collector replaceable and the core reusable.
- **Worth knowing:**
  - A relative import is resolved against the module's own package, and `from submeter import x` counts as importing `submeter.x`, so neither form slips past the rule.
  - `programs` sits at layer 3 beside `cli`. The PROGRAMS set names its three programs, collector, server and launcher, and a package under `programs` that is not in it fails the test.
  - `alerts` and `report` are at layer 2 (decision B9 (a)); both may import only from lower layers.
  - Add a new package to the LAYER table when you create one, and a new program to PROGRAMS.
- **Builds toward:** Tests

### `tests/test_fixed_rules.py`

356 lines · [open the file](../tests/test_fixed_rules.py)

The three fixed rules, checked from the source itself: no call in `src/submeter` changes another process, nothing asks to elevate, nothing imports a network client; the runtime dependencies are pydantic, psutil and typer only; and no field of `Settings`, or of a model under it, turns on a forbidden action.

- **Why it exists:** A broken fixed rule stops the build at once (docs/PLAN.md 6.11 item 5), on every push and without running Submeter.
- **Worth knowing:**
  - Each check is a function taking a root folder, a `pyproject.toml` or a model class, and each runs once on the package and once on a planted copy under `tmp_path`, which it must catch.
  - `nice`, `ionice`, `cpu_affinity` and `rlimit` count only when called with an argument; `suspend`, `resume`, `kill`, `terminate` and `send_signal` count however they are called. The Win32 actions count as a bare name, an attribute or a string constant; `SetInformationJobObject` is allowed only in `providers/windows/job.py`.
  - It finds names as written. A ctypes name computed at run time, or a dependency's own code, is not seen (K48); the run-time checks of P1-W1-T4 and P2-W5-T4 cover part of that.
- **Builds toward:** Tests
