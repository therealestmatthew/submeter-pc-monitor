# P0-W6a-T1 · An unavailable CPU figure is never 0

## Identity

| Field | Value |
| --- | --- |
| Task | `P0-W6a-T1`, an unavailable CPU figure is never 0 (unplanned) |
| Phase | P0, decision probes, CI and the baseline repairs (`docs/PLAN.md` 3.4) |
| Wave | P0-W6a, a wave inserted after P0-W6 and before gate P0 (prompt 5.2 step 3; `docs/PLAN.md` 5.3 note and 5.5), width 3; the other tasks of the wave: P0-W6a-T2, P0-W6a-T3 |
| Plan entry | none: an unplanned task (`docs/PLAN.md` 5.5, which names it; prompt 5.2 step 3). Its row is in `docs/STATUS.md` section 10, "P0-W6a-T1, an unavailable CPU figure is never 0", with its cause, planning defect PD-008 (`docs/STATUS.md` section 9), found from RQ-44 (section 7.8). The owner chose to fix it before gate P0 and settled the bucket rule (`docs/STATUS.md` 7.16, items 5 and 6, 2026-12-02); the lead's answers for this card are in the dispatch of the plan writer of 2026-12-02 and are written into Work below, and its answers to CQ-24 to CQ-26 (2026-12-02) are under Questions for the lead |
| Depends on | P0-W5-T1 (merged at `cc55a31`), P0-W6-T1 (merged at `d56f76c`) and P0-W6-T2 (merged at `1eb8f70`): this task changes files and test files those tasks changed, and keeps the mutation script of P0-W6-T1 and the probe of P0-W6-T2 working |
| Blocked by | none |
| Size | L (`docs/PLAN.md` 3.1, Size: about 300 to 600 changed lines). Estimate: **about 350 to 520 changed lines** in 16 files. Source and scripts about 120 to 180: `rollup.py` 30 to 45 (the accumulator and `merge`), `rules.py` 15 to 20, `sampler.py` 15 to 25 with its docstring, `restricted_share.py` 25 to 40 (the unavailable and the partial share, CQ-25), `mutation_check.py` 15 to 25 (one mutant's text and two new mutants), `core/models.py` 8 to 12, `top.py` 5 to 8, `raw.py` 2 to 4. Tests about 230 to 340: the eleven rows under Tests first, and the existing tests that strict mypy rejects once two fields become optional (`tests/test_attribution.py` lines 61 and 198, `tests/test_rollup.py` line 25, and the `cpu` parameter of `workload` and `workload_store` in `tests/builders.py`). Compared with P0-W5-T1, which changed the same records and most of the same files for four figures (I/O, growth-unit memory, the total memory unit, GPU) and finished at 556 changed lines in 12 files: this task does the same for one figure, CPU, and adds the sampler, the probe script and the mutation script; about 60 to 85% of it. `docs/STATUS.md` section 10 expected M (about 200 to 300); the estimate is above that because of the test fixes strict mypy forces and the two scripts. The upper end is under 600, so this card writes no exception to check 5 of prompt 3.5 |
| OS | either: portable code, tested on CI-W and CI-L. The mutation check runs on the builder's system (about 7 to 9 minutes on Linux, RQ-56) |
| Branch | `task/P0-W6a-T1` |
| Base commit | Not on this card: B is in the dispatch message and in `docs/STATUS.md` (prompt 5.2 step 7) |

## Goal

At B one case still turns an unavailable CPU figure into 0: the sampler credits 0 when a process's current CPU reading is None (`sampler.py:119` and `:125`, and in a gap batch `:117`), `WorkloadSample.cpu_s` and `Bucket.cpu_s` are `float`, and `workload_raw.cpu_s` is `NOT NULL`, so a workload none of whose processes has a CPU reading gets `cpu_s` 0.0 with `cpu_missing` equal to its process count, and a bucket over such samples adds them to active time and to the cores histogram as zero-core seconds (PD-008; RQ-44). After this task a process whose current CPU reading is None has `ProcessSample.cpu_s` None; a workload none of whose members has a CPU reading has `WorkloadSample.cpu_s` None (stored as NULL, printed `n/a` by `top` and `null` by `top --json`); a bucket none of whose samples has a CPU figure has `Bucket.cpu_s` None with `Bucket.cpu_missing` counting what was missing; and a sample with no CPU figure adds nothing to `active_s` or to the cores histogram (`docs/STATUS.md` 7.16 item 6). `scripts/probes/restricted_share.py` reports the share as unavailable when a row's CPU is null, instead of exiting with an error. Each of these is shown by a test that fails at B.

## Advances

Components 01 (`core.models`), 07 (`collector.sampler`), 09 (`store.raw`), 10 (`store.rollup`), 12 (the `top` command) and 15 (`attribution`). The sampler half of I16 (`docs/review/02-rulings.md`, I16: "R42's planned task then makes ProcessSample.cpu_s float | None: when the current reading is None the sample's CPU is None and aggregate() counts the process among members missing CPU; when only the earlier reading is None, the sampler credits 0 as for an older process seen for the first time"), which no P0 card owned (PD-008). I15 for the CPU figure ("If no member is readable, the figure is unavailable (None, printed n/a)"). R42 and R57, as I16 joins them. Planning defect PD-008; RQ-44. The tool beside the code: the mutation check (`scripts/mutation_check.py`, P0-W6-T1; R110).

## Owns

- `src/submeter/core/models.py`: changed (`WorkloadSample.cpu_s` and `Bucket.cpu_s` optional; `Bucket.cpu_missing` added)
- `tests/builders.py`: changed (the `cpu` parameter of `workload` and `workload_store` accepts None; builder's choice of a helper that sums workload CPU in tests)
- `tests/test_models.py`: changed
- `src/submeter/collector/sampler.py`: changed
- `src/submeter/attribution/rules.py`: changed
- `src/submeter/store/raw.py`: changed (`workload_raw.cpu_s` nullable)
- `src/submeter/store/rollup.py`: changed
- `src/submeter/cli/top.py`: changed
- `tests/test_sampler.py`: changed
- `tests/test_attribution.py`: changed
- `tests/test_raw.py`: changed
- `tests/test_rollup.py`: changed
- `tests/test_cli_top.py`: changed
- `scripts/probes/restricted_share.py`: changed
- `tests/test_probe_step1.py`: changed
- `scripts/mutation_check.py`: changed

No other task of P0-W6a owns any of these paths (`docs/tasks/P0-W6a-T2.md`, Owns: `scripts/probes/owner_summary.py` and `tests/test_probe_owner_summary.py` only; `docs/tasks/P0-W6a-T3.md`, Owns: `docs/review/ground-windows/probes-procedure.md` and `tests/test_probe_procedure.py` only; `docs/PLAN.md` 4.4, P0-W6a). Nothing here is under an owner task's folder (`docs/review/ground-windows/step1/`, `docs/review/ground-windows/probes/`).

What was checked against the merged code at `1eb8f70` to fix this list, from the plan writer's proposal in PD-008 and `docs/STATUS.md` section 10:

- **Added: `scripts/mutation_check.py`.** Its mutant "sampler: a delta above interval times cores is not capped" needs the text `            if cpu_s > limit:` to occur exactly once in `sampler.py` (`mutation_check.py:287-293`). Once the credited CPU may be None, that comparison fails strict mypy and must become a test that skips None (Work 2), so the text no longer occurs, and the script stops at that mutant with `text found 0 times, not once` and exit 1 (`mutation_check.py:437-441`), before it prints its counts. No test runs the mutation script, so only a run of it shows this. The task therefore owns the script, corrects that mutant, and keeps the run at `34 of 34 R110 mutants caught` (Acceptance 5).
- **Removed: `scripts/platform_check.py`.** It reads no `WorkloadSample` or `Bucket` field: `check_reconciliation` (`platform_check.py:114-140`) already skips a process whose CPU is None on either snapshot and a sample whose CPU is None (`:122-130`), and `check_provider` counts `ProcessCounters.cpu_s is None` (`:84`). It runs the sampler and is still run as Acceptance 6, read-only.
- **Not owned: `scripts/probes/bulk_snapshot.py` and `tests/test_probe_bulk.py`.** The merged probe does no arithmetic on `WorkloadSample.cpu_s` or `Bucket.cpu_s`: it passes `aggregate`'s result to `RawFile.write` and counts it (`bulk_snapshot.py:632`, `:638`, `:647`, `len(workloads)` only), never builds a `Bucket`, and its only CPU reads are on `ProcessCounters` (`:251`, `:817`). Its smoke run in `tests/test_probe_bulk.py` writes workload rows through `RawFile`, which accepts NULL after this task. mypy does not check `scripts/` (`docs/PLAN.md` 4.2, row `scripts/platform_check.py`), and `tests/test_probe_bulk.py` asserts only `ProcessSample.cpu_s` of processes with readings (`:289`, `:291`).
- **Not owned: `src/submeter/store/query.py`, `src/submeter/analysis/growth.py`, `tests/test_query.py`, `tests/test_growth.py`.** None of them reads `WorkloadSample`, `Bucket` or any `cpu_s` (`git grep -n 'cpu_s\|Bucket\|WorkloadSample'` finds nothing in them); `query.py` imports only `Record` and `Tier`, `growth.py` only `Record`.
- **Not owned: `tests/test_psutil_provider.py`.** Its `test_a_failed_cpu_read_is_no_baseline` (`:186-194`) asserts the third batch, whose earlier reading is None and current reading is 500 s: still 0.0 under I16. `tests/test_cli.py:23` reads only the keys of `top --json`.

Any other path is a change request (`docs/PLAN.md` 4.3).

## Reads

- This card; `AGENTS.md` (unavailable never zero and never an estimate; records are frozen Pydantic models in `core/models.py`; providers return counters and only the sampler makes deltas; a change in behaviour starts with a failing test).
- `docs/review/02-rulings.md`: I16 (line 160), I15 (line 159), I9 (line 151), R57 (line 38 and its note at line 283), R38 (line 19).
- `docs/STATUS.md` section 9, PD-008; section 10, this task's row; section 7.16, items 5 and 6 (the owner's decisions); section 7.8, RQ-44 and RQ-47.
- `docs/06-storage.md:123` (full, partial and unavailable: "never as 0") and `:125` (raw and history columns are nullable, NULL meaning unavailable).
- `src/submeter/collector/sampler.py`: the module docstring (lines 1-28), `ingest` (68-105, the cap at 84-92) and `_credit` (107-126).
- `src/submeter/core/models.py`: `ProcessSample` (158-182), `WorkloadSample` (209-239), `Bucket` (242-280).
- `src/submeter/attribution/rules.py`: `_Total` (231-306) and `aggregate` (309-335).
- `src/submeter/store/rollup.py`: `_plus`, `_io_missing`, `SeriesAccumulator` (26-126) and `merge` (155-212).
- `src/submeter/store/raw.py`: the schema (35-57), `write` (160-176, the workload rows), `workload_samples` (285-294).
- `src/submeter/cli/top.py` (lines 35-57) and `tests/test_cli_top.py` (the stubbed provider).
- `scripts/probes/restricted_share.py` (all of it, 117 lines) and `tests/test_probe_step1.py` lines 101-160.
- `scripts/mutation_check.py`: the docstring, `Mutant` (53-59), the control (63-69), the rollup mutants (175-192), the P0 mutants (277-357) and `main` (419-462).
- `tests/builders.py` lines 37-99 (`proc`, `snap`, `workload`, `workload_store`, `process`) and 107-140 (`bucket`, `sample`, `cpu_total`).

## Uses

- `ProcessCounters.cpu_s: float | None`, None when the read was refused or failed (P0-W4-T1, R57); the psutil provider writes None and marks the process restricted (`psutil_provider.py:219`, `:223-229`).
- `ProcessSample.cpu_s: float | None` (P0-W5-T1); `WorkloadSample.cpu_missing: int | None` and `Bucket.io_missing: int | None` (P0-W5-T1, RQ-47).
- `Snapshot.started_per_s` and `started_origin_s`, by which `_born_since` decides that a process was born in the interval (P0-W4-T1).
- `histogram.add`, `histogram.merge`, `histogram.percentile` (`core/histogram.py`; `percentile` returns None for an empty histogram, line 73-79).
- The mutation script's rule: each mutant's `find` text must occur exactly once in its file, or the script stops with exit 1 (`mutation_check.py:437-441`).

## Provides

- `ProcessSample.cpu_s` is None whenever the process's current CPU reading is None, in every batch, a gap batch included: for a process seen before, for a process born in the interval and for an older process seen for the first time. In a gap batch a process with a current reading is still credited 0.0 by the gap rule, unchanged. A current reading after an earlier None is credited 0.0, as I16 and R57 say. The cap at interval times logical cores applies to a figure only: a None is never capped and never counted in `SampleBatch.capped_deltas`.
- `WorkloadSample.cpu_s: float | None`, still a required field (no default, as `test_unavailable_is_none_on_the_figures_a_process_may_not_give` asserts for the I/O and memory fields): None when none of the workload's polled processes has a CPU reading, with `cpu_missing` equal to the number of those processes; a partial sum with the count when some have one; a full sum with `cpu_missing` 0 when all have one (I15). A tagged workload still reports its kernel group's CPU, with `cpu_missing` 0 (`_Total.use_group`).
- `Bucket.cpu_s: float | None`, still required, and `Bucket.cpu_missing: int | None = None`: the sum over the samples with a CPU figure, None when none has one; `cpu_missing` adds up the samples' `cpu_missing`, as `io_missing` adds up theirs (`docs/STATUS.md` 7.16 item 6). A sample with no CPU figure adds its interval to `covered_s`, its counts to `samples`, `started` and `processes_max`, and its I/O and memory as today, but nothing to `active_s` or to `cores_hist`. `merge` keeps None the same way (`_plus`) and sums `cpu_missing`.
- `workload_raw.cpu_s` is `REAL` without `NOT NULL`; a NULL comes back as None from `RawFile.workload_samples`. `SCHEMA_VERSION` stays 1 (I9; as P0-W5-T1 made the I/O and memory columns nullable).
- `submeter top` prints `n/a` in the cores column for a workload whose CPU is None; `submeter top --json` prints `null` for its `cpu_s` (already so through `model_dump(mode="json")`).
- `scripts/probes/restricted_share.py`: a list in which any row's `cpu_s` is `null` gives a share of None, a printed line that says the share is unavailable and how many rows have no CPU figure, and exit 0. A list with no null row but a row whose `cpu_missing` is above 0 gives the share, marked partial with the number of processes missing a CPU reading (CQ-25).
- `scripts/mutation_check.py`: the cap mutant corrected; two P0 mutants added for this task's behaviour; the run ends `34 of 34 R110 mutants caught`.
- Later readers: every later holder of these files reads CPU as optional: P1-W1-T1 (`cli/top.py`), P2-W1-T2 (the sampler, rules, raw, rollup, `top`, and its rewrite of the gap rule, R38), P2-W1-T1 and P3-W1-T1 (`core/models.py`), P3-W2-T2 (the rollup into history). `docs/14-baseline-modules.md` drops its note that nothing produces None yet (RQ-44), from the builder's docs/14 lines (C6).

## Work

In this order. Each step keeps the seven checks passing at its end; the test-only commit comes first (Tests first).

1. **The records** (`core/models.py`). `WorkloadSample.cpu_s: float | None`, required, with a comment like the one on `ProcessSample.cpu_s` (line 171). `Bucket.cpu_s: float | None`, required; `Bucket.cpu_missing: int | None = None`, placed after `io_missing`, with the comment "processes missing a CPU reading, summed over the samples". The `Bucket` docstring says the CPU sum, like the I/O sums, keeps the samples that have one and is None when none has. Nothing else in the file changes. Within choice C7 (see Rules). `tests/builders.py`: `workload` and `workload_store` take `cpu: float | None`.
2. **The sampler** (`collector/sampler.py`). `_credit` returns `tuple[float | None, int | None, int | None]`:
   - gap: `None if now.cpu_s is None else 0.0`, as the same branch already gives `_zero(...)` for I/O, which keeps an unreadable I/O figure None (`sampler.py:117`). I16 makes no exception for a gap batch, and without this a gap batch would still give a workload with no CPU reading `cpu_s` 0.0 with `cpu_missing` 0, which `top --seconds` above 30 reaches today against the default `gap_after_s` of 30 s (`top.py:21`; `sampler.py:62`). The gap rule itself, what a gap credits a process that has a reading (0.0 today), is not changed: it is R38's, with R39, R55, R59 and I1 to I6 (`docs/review/02-rulings.md`), and P2-W1-T2's, which rewrites the gap test. (The lead's earlier answer (2), to leave the gap branch as it is, was withdrawn after plan review 013.) The docstring's list says so, and names P2-W1-T2. No `find` text of `scripts/mutation_check.py` is on the gap branch's line: the R110 gap mutant's text, `elapsed > self._gap_after_s or `, is in `ingest` (line 81) and stays as it is.
   - current reading None (`now.cpu_s is None`): `None`, whether `before` is known or not, and whether the process was born in the interval or is older (I16; the lead's answer (1)).
   - `before` known and its reading None, current reading present: `0.0`, "no baseline" (I16, R57).
   - `before` known, both readings present: `max(0.0, now.cpu_s - before.cpu_s)`, unchanged.
   - first sighting, born in the interval, current reading present: `now.cpu_s` (no `or 0.0` any more: None is handled above).
   - first sighting, older, current reading present: `0.0`, unchanged.
   The cap in `ingest` applies only when the figure is not None, and only a capped figure counts in `capped`. `_sample` takes `cpu_s: float | None`. The module docstring's third case says: a CPU reading that is None now gives the interval no CPU figure (None, counted as missing by `aggregate`, I16); a None before a reading gives no baseline and credits 0 (R57). Keep the two lines `            if now.cpu_s is not None and before.cpu_s is not None:` and `                cpu_s = max(0.0, now.cpu_s - before.cpu_s)` exactly as they are, one after the other, so that the control mutant and the R57 mutant of `scripts/mutation_check.py` (lines 63-69 and 278-286) still find their text once; builder's choice how the None case is written around them.
3. **`aggregate`** (`attribution/rules.py`). `_Total.cpu_s: float | None = None`; `add` counts a None as missing (the line `            self.cpu_missing += 1` stays as it is, for the P0 mutant at `mutation_check.py:301-306`) and otherwise adds the reading to the sum, starting the sum at the first reading; `use_group` is unchanged in effect (the group's CPU, `cpu_missing` 0). The sort in `aggregate` puts the largest CPU first and every workload whose CPU is None after every workload with a figure, keeping their relative order (CQ-24). The docstring's "never 0" already covers CPU.
4. **The raw file** (`store/raw.py`). In `_SCHEMA`, `workload_raw`'s `cpu_s REAL NOT NULL` becomes `cpu_s REAL`. `process_raw.cpu_s` stays `NOT NULL`: the writer only ever writes the pending sum there, which skips None already (`raw.py:186-187`). `SCHEMA_VERSION` stays 1 (I9). No migration: `CREATE TABLE IF NOT EXISTS` leaves a file made before this change as it is, and no raw file outlives a test or a probe run in P0 (the probes write theirs in a temporary folder).
5. **The rollup** (`store/rollup.py`). In `SeriesAccumulator.add`, a sample whose `cpu_s` is None adds nothing to the CPU sum, to `active_s` or to the cores histogram, and everything else as today; a sample with a figure is handled as today. The CPU sum keeps None until a sample gives a figure (`_plus`, made to serve a float as well as an int, or a second function: builder's choice, but the text `    if part is None:\n        return total\n` must still occur exactly once in the file, for the P0 mutant at `mutation_check.py:322-327`). `cpu_missing` adds each sample's count: its `cpu_missing` when the sample kept one; otherwise its `processes` when its `cpu_s` is None and 0 when not, as `_io_missing` does for I/O (CQ-26). `close` writes `cpu_s` and `cpu_missing`. `merge` sums `cpu_s` and `cpu_missing` with `_plus`, so a merge of buckets none of which has a CPU figure gives None. Keep the texts `histogram.add(self._cores, histogram.CORES, cores, interval)`, `            self._active_s += interval` and `if cores >= self._active_share:` once each, for the R110 mutants at `mutation_check.py:175-192`.
6. **`top`** (`cli/top.py`). The cores column prints `n/a`, right-aligned in its 8 characters, for a workload whose `cpu_s` is None, through a helper like `_size` (builder's choice). `--json` needs no change; the tests show it prints `null`.
7. **The probe script** (`scripts/probes/restricted_share.py`). A row whose `cpu_s` is JSON `null` is no longer an error. When any row's `cpu_s` is null the share is None and `describe` says the share is unavailable and how many of the rows have no CPU figure (the words `unavailable` and `no CPU figure` appear in the line); the sums it prints read `n/a` where they would include a null row; the restricted row's `processes` is still printed; `main` returns 0. A row with no `cpu_s` key or a value that is neither a number nor null is still an error, exit 2, as at B. When no row is null but any row's `cpu_missing` is above 0 (a partial sum), the share is printed as at B and marked partial with the summed `cpu_missing` of the rows, the number of processes missing a CPU reading (the line holds `partial` and that number; CQ-25, answered by the lead: a share computed from a partial sum must not read as a whole one, R42 and `AGENTS.md`, "never as an estimate"). A `cpu_missing` that is absent or null counts 0, so a list saved at an earlier commit, P0-O1's included, prints exactly what it prints at B; one that is neither a number nor null is an error, exit 2. A list with no null row and no `cpu_missing` above 0 prints exactly what it prints at B. The module docstring says so. (P0.5's figures come from P0-O1's personal PC run at the P0-W1 integration commit, where this script is as at B; this change is for any later run.)
8. **The mutation script** (`scripts/mutation_check.py`). Correct the mutant "sampler: a delta above interval times cores is not capped" so that its `find` is the cap's new test as written in step 2 (for example `cpu_s is not None and cpu_s > limit`) and its replacement turns the cap off (for example `cpu_s is not None and False`), still of kind `P0`. Add two mutants of kind `P0`, each with a `find` that occurs once: "sampler (I16): a missing current CPU reading is credited 0", which makes the None case of step 2 give 0.0, caught by `test_an_unreadable_current_cpu_reading_gives_none`; and "rollup (I16): a sample with no CPU reading counts as zero-core time", which makes `add` treat a None `cpu_s` as 0.0 for `active_s` and the cores histogram, caught by `test_a_bucket_whose_samples_have_no_cpu_reading_is_unavailable` (the plan entry of P0-W6-T1 adds mutants "for the code P0 changed", `docs/PLAN.md` 3.4). Change no R110 mutant and no other P0 mutant, unless its `find` text no longer occurs once after steps 2 to 5; then say which in the report, with the reason.
9. **Existing tests that strict mypy rejects** once the two fields are optional: `tests/test_attribution.py:61` and `:198` and `tests/test_rollup.py:25` sum `cpu_s` over `WorkloadSample`s. Change them so that they assert the same values with every figure checked not None (for example a helper beside `cpu_total` in `tests/builders.py` that asserts no None and sums: builder's choice), not by treating None as 0. Change no other assertion of an existing test, except the last line of `test_a_refused_then_readable_cpu_read_credits_zero` (Tests first).
10. **docs/14**: lines for `core/models.py` (the two fields and `Bucket.cpu_missing`), `collector/sampler.py` (the None case), `store/rollup.py` (a sample with no CPU figure), `store/raw.py` (the nullable column) and `cli/top.py`, and the removal of the note that nothing produces None yet (RQ-44), in the task report under "docs/14" (C6; `docs/PLAN.md` 4.1 rule 6).

## Tests first

The first commit after B changes only the test files below and `tests/builders.py` (the `cpu: float | None` parameters, which the new tests need to type-check), and nothing else (prompt 3.4 step 4). Its CI run must show what `docs/PLAN.md` 7.2 step 1 expects: mypy errors only in this task's test files (passing None where a `float` is required, until step 1), the failed or errored tests exactly the ones below, every other test passed, on both runners.

| Test | Asserts | Fails at B because |
| --- | --- | --- |
| `tests/test_sampler.py::test_an_unreadable_current_cpu_reading_gives_none` (new) | After `snap(1000, [proc(1, 5.0), proc(2, None), proc(5, 1.0)])`, the batch of `snap(1001, [proc(1, None), proc(2, None), proc(3, None, started=1001), proc(4, None, started=50), proc(5, 1.25)])` gives `cpu_s` None for pids 1 (a reading, then none), 2 (none, then none), 3 (born in the interval with no reading) and 4 (older, first seen, no reading), and 0.25 for pid 5; `capped_deltas` is 0 | the sampler credits 0.0 to pids 1 to 4 (`sampler.py:119` and `:125-126`) |
| `tests/test_sampler.py::test_a_gap_batch_keeps_a_missing_cpu_reading_none` (new) | After `snap(1000, [proc(1, 5.0), proc(2, None), proc(3, 2.0)])`, the batch of `snap(1040, [proc(1, 6.0), proc(2, None), proc(3, None)])` (40 s, past the default `gap_after_s` of 30 s) is a gap; pid 1, which has a reading, is credited 0.0 by the gap rule; pids 2 and 3, whose current reading is None, have `cpu_s` None; `capped_deltas` is 0 | the gap branch credits 0.0 to every process (`sampler.py:117`) |
| `tests/test_sampler.py::test_a_refused_then_readable_cpu_read_credits_zero` (existing; its last assertion changed) | as at B, a None then a reading credits 0.0 (I16, R57) and the next reading its delta 0.5; then a reading of None gives `cpu_s` None (was `== 0.0`) | the sampler credits 0.0 for the last reading |
| `tests/test_attribution.py::test_a_workload_none_of_whose_members_has_cpu_reads_none` (new) | Two members of workload `game` (a rule on exe `game`) with `cpu_s=None` and one unattributed process with `cpu_s=0.0`: `game` has `cpu_s` None, `cpu_missing` 2, `processes` 2, and comes after the unattributed workload (0.0); with `kernel_workloads={"game": GroupTotals(cpu_s=0.6, io_read_bytes=None, io_write_bytes=None, processes=2)}` the same batch gives `game` `cpu_s` 0.6, `cpu_missing` 0 and source `kernel` | `_Total.cpu_s` starts at 0.0, so `game` reads 0.0 |
| `tests/test_raw.py::test_a_raw_row_with_no_cpu_comes_back_none` (new) | A `workload_store(DAY0, None, 1.0, workload="restricted", processes=3, cpu_missing=3)` written with `RawFile.write` and read back with `RawFile.workload_samples` equals what was written; `SELECT cpu_s FROM workload_raw` on the file gives `(None,)` | `WorkloadSample` refuses `cpu_s=None` (and the column is `NOT NULL`) |
| `tests/test_rollup.py::test_a_bucket_whose_samples_have_no_cpu_reading_is_unavailable` (new) | Two samples in one hour with `cpu_s` None, 1 s and 2 s, `cpu_missing` 2 and 3: the bucket has `cpu_s` None, `cpu_missing` 5, `active_s` 0.0, `sum(cores_hist)` 0, `cores_percentile(..., 95)` None, `covered_s` 3.0 and `samples` 2. With a third sample of 1.0 CPU-s over 1 s and `cpu_missing` 0: `cpu_s` 1.0, `cpu_missing` 5, `active_s` 1.0, `sum(cores_hist)` 1.0, `covered_s` 4.0. A sample with `cpu_s` None, `cpu_missing` None and `processes` 4 adds 4 to `cpu_missing` (CQ-26). `merge` of the mixed bucket and a next-hour bucket with only None samples gives `cpu_s` 1.0 and the summed `cpu_missing`; `merge` of the None-only bucket alone gives `cpu_s` None | `WorkloadSample` refuses `cpu_s=None` (and at B a 0 would be added to the histogram and covered time) |
| `tests/test_cli_top.py::test_top_prints_na_for_a_workload_with_no_cpu_reading` (new) | With the stubbed provider of the file, whose two Restricted processes have CPU None on both snapshots (and the third a reading): the `restricted` row's cores column reads `n/a`; the `unattributed` row's reads a number | the sampler credits 0.0, so the row reads `0.00` |
| `tests/test_cli_top.py::test_top_json_prints_null_for_a_workload_with_no_cpu_reading` (new) | The same run with `--json`: the `restricted` row has `"cpu_s": null` and `"cpu_missing": 2`; the `unattributed` row has a number | the row has `0.0` |
| `tests/test_models.py::test_a_workload_and_a_bucket_cpu_may_be_unavailable` (new) | `workload_store(DAY0, None, 2.0).cpu_s is None`; `bucket(cpu_s=None, cpu_missing=3)` has `cpu_s` None and `cpu_missing` 3; `bucket().cpu_missing is None`; `Bucket.model_fields["cpu_s"].is_required()` and `WorkloadSample.model_fields["cpu_s"].is_required()` | both fields refuse None, and `Bucket` refuses the unknown field `cpu_missing` |
| `tests/test_probe_step1.py::test_restricted_share_is_unavailable_when_a_row_has_no_cpu` (new) | `TOP_LIST` with the `restricted` row's `cpu_s` None: `found.share is None`, `describe` holds `unavailable` and `no CPU figure`; the same with the `unattributed` row's `cpu_s` None and the restricted row's a number: share None; saved as P0-O1 saves it (a `$ ` line, the JSON, `exit=0`) and given to `main`: returns 0 and prints `unavailable`; a row with no `cpu_s` key: `main` returns 2 | `_number` raises `ValueError` on null, so `main` prints `error:` and returns 2 |
| `tests/test_probe_step1.py::test_restricted_share_is_partial_when_a_row_misses_cpu` (new) | `TOP_LIST` with `"cpu_missing": 3` on the `restricted` row and 0 on the others: `found.share` is 0.25 as at B, and `describe` holds `partial` and `3`; with `cpu_missing` 1 on the `unattributed` row as well, `describe` holds `4`; `TOP_LIST` as it is (no `cpu_missing` key) gives a `describe` without `partial`, the line it gives at B; saved as P0-O1 saves it and given to `main`: returns 0 and prints `partial` | `restricted_share.py` never reads `cpu_missing`, so the line has no `partial` |

The existing `test_sampler_records_a_gap_instead_of_a_spike` (`tests/test_sampler.py:40-47`) still passes unchanged: its process has a reading on both sides, so the gap rule still credits it 0.0. `top_row` in `tests/test_probe_step1.py` takes `cpu_s: float | None`. `test_bucket_takes_each_optional_field` adds `"cpu_missing": 6` to its values (it then fails at B too: the field is unknown). Builder's choice how the `top` tests make the Restricted processes' CPU None (the file's `watched` passes one CPU value to all three processes today).

## Acceptance

Run in the builder's working copy at the branch tip.

1. `uv run pytest tests/test_sampler.py tests/test_attribution.py tests/test_raw.py tests/test_rollup.py tests/test_cli_top.py tests/test_models.py tests/test_probe_step1.py -q -rfE` → no `failed`, no `error`; the report names the count.
2. The seven checks of `AGENTS.md`, each exit 0, with the system named. Every CI job of the last change commit passed.
3. Ownership: `git diff --name-only <B>..HEAD` → only the 16 paths under "Owns".
4. Tests first: `git diff --name-only <B> <test-only commit>` → only `tests/` files under "Owns"; its CI run as under Tests first.
5. `uv run python scripts/mutation_check.py` → exit 0, no line `text found`, and the last line `34 of 34 R110 mutants caught, <p> of <q> P0 mutants caught (control excluded)` with `q` two more than at B and the two new mutants and the corrected cap mutant each `caught`. The builder runs it once at B and once at the tip and puts both last lines in the report; a P0 mutant caught at B that survives at the tip is a defect of this task. (About 7 to 9 minutes each on Linux, RQ-56.)
6. `uv run python scripts/platform_check.py` → ends with `<N> results, 0 failed` (read-only: the script is not changed; it runs the changed sampler).
7. `grep -n 'cpu_s REAL' src/submeter/store/raw.py` → two lines: `workload_raw`'s, without `NOT NULL`, and `process_raw`'s, with it. `grep -n 'SCHEMA_VERSION: Final = 1' src/submeter/store/raw.py` → one line.
8. `git grep -n 'or 0.0' -- src/submeter/collector/sampler.py` → prints nothing (no None read as 0).

## Gate evidence

S1 and S2 at G0 (the seven checks on both runners; no strict expected failure). Section 1.2, row D13 ("a metric that cannot be measured is recorded as unavailable, never as zero"). P0.13: `scripts/mutation_check.py` still runs to its counts at G0, with every R110 mutant caught (`docs/PLAN.md` 6.4). Planning defect PD-008 is corrected by this task.

## Rules that bear on this task

- `AGENTS.md`: a metric the system cannot deliver is reported as unavailable, never as zero and never as an estimate. This task removes the last case RQ-44 names. It must not move the 0 elsewhere: no `or 0.0`, `or 0` or `if x is None: 0` on a CPU figure anywhere it changes, except where I16 credits 0 for a missing earlier reading.
- `AGENTS.md`: providers return cumulative counters, and only the sampler turns them into deltas. The provider is not changed.
- `AGENTS.md`: records are frozen Pydantic models in `core/models.py` that refuse unknown fields. **C7** (`docs/PLAN.md` 5.7; 3.1, Records; 4.2, row `core/models.py`): records stay in `core/models.py`, held by one task at a time, "the first-wave contract task, or a P0 repair that changes record types". This task is a P0 repair that changes record types, and it is the only task of P0-W6a that holds `core/models.py`, `tests/builders.py` and `tests/test_models.py` (P0-W6a-T2 and P0-W6a-T3 hold none of them), as P0-W3-T1, P0-W4-T1 and P0-W5-T1 each held them alone in their P0 waves. It is the fourth P0 task to hold `core/models.py`, after P0-W3-T1, P0-W4-T1 and P0-W5-T1, and plan 3.1 "Records" allows exactly this: "in each phase one task owns `core/models.py` with `tests/builders.py` and `tests/test_models.py` (plan choice C7): the first-wave contract task, or a P0 repair that changes record types". So it is within C7 as the plan applies it in P0, and no choice of 5.7 changes; `docs/PLAN.md` 4.2 lists it among the holders of `core/models.py`, `tests/builders.py` and `tests/test_models.py`. The holder of P2 is P2-W1-T1, in a later phase.
- `AGENTS.md`: each data file has one writer. The raw schema changes in place, and `SCHEMA_VERSION` stays 1 (I9; the lead's answer (4)).
- `AGENTS.md`: a change in behaviour starts with a failing test (Tests first). Code must pass on Windows and on Linux.
- I16, read exactly: a None current reading gives None; a None earlier reading with a current reading gives 0, "as for an older process seen for the first time" (`docs/review/02-rulings.md:160`). R57: a None is never a baseline. R38 and I1 to I6: the gap rule, what a gap credits a process that has a reading, is not changed here (P2-W1-T2); in a gap batch a missing current reading gives None like everywhere else (Work 2).
- The owner's decision of 2026-12-02 (`docs/STATUS.md` 7.16 item 6): a bucket with no CPU reading is stored as unavailable with its missing count and adds nothing to active time or the CPU spread, as missing memory readings are handled.
- Fixed rules 1 to 3: not touched. The scripts read only what they read at B.
- `docs/PLAN.md` 4.1 rule 5: this card, `docs/PLAN.md`, `docs/STATUS.md` and `docs/14-baseline-modules.md` are the lead's; the builder changes none of them.

## Questions for the lead

New with this card: CQ-24 to CQ-26, answered by the lead on 2026-12-02 and recorded by the lead in `docs/STATUS.md` 7.3 under these ids. The card is written for the answers. The lead's answers of 2026-12-02 given to the plan writer (the sampler rule; the gap branch, answered at first as "stays as it is" and changed after plan review 013 to the rule of Work 2; `WorkloadSample.cpu_s`, the nullable column with `SCHEMA_VERSION` 1, `top`'s n/a and null, the probe script's unavailable share, the ownership checks) are written into Work and are not questions.

- `CQ-24` (answered: the default): where a workload whose CPU is None sorts in `aggregate`'s order ("largest CPU user first", `rules.py:315`). Answer: after every workload with a figure, keeping their relative order (Work 3; `test_a_workload_none_of_whose_members_has_cpu_reads_none`).
- `CQ-25` (answered, not the default): `restricted_share.py` on a row whose `cpu_s` is a number but whose `cpu_missing` is above 0. The default was to print the share as at B. Answer: the share is printed and marked partial with the count of processes missing a CPU reading; a null in any row still makes the share unavailable. Reason: R42 and `AGENTS.md` ("never as an estimate"): a share computed from a partial sum must not read as a whole one. Applied in Provides, Work 7 and `test_restricted_share_is_partial_when_a_row_misses_cpu`.
- `CQ-26` (answered: the default): the count a bucket adds for a sample whose `cpu_s` is None but which kept no `cpu_missing`. Answer: all its `processes`, as `_io_missing` does for I/O (`rollup.py:33-39`); a sample with a figure and no count adds 0 (Work 5; `test_a_bucket_whose_samples_have_no_cpu_reading_is_unavailable`).

## Review notes

### Round 1

- Reviewer agent id: a61169d5253d8144d
- Date: 2026-12-02 17:54
- Verdict: PASS
- Reply (word for word):

> PASS
>
> I reviewed P0-W6a-T1, round 1: branch origin/task/P0-W6a-T1, B = 6e94aec, test-only commit aad44d1, last change commit 0f3c69a, report dbcd49b. I ran everything on Linux (Ubuntu, kernel 7.0.0-43, Python 3.13.13) in my own working copy at 0f3c69a. I committed and pushed nothing, planted no fault, and `git status --short` is empty.
>
> 1. Ownership: passes. `git diff --name-only 6e94aec 0f3c69a` lists 16 paths, and every one is on the card's Owns line. Nothing else changed.
>
> 2. Tests first: passes.
>    - The first commit is aad44d1, and `git diff --name-only 6e94aec aad44d1` lists only `tests/builders.py` and seven `tests/test_*.py` files the card owns.
>    - CI run 46985118997 (aad44d1) failed on checks-linux and checks-windows. On both, ruff passed, and the three mypy runs found 13 errors, all in this task's test files: `tests/test_rollup.py` 128 to 150, `tests/test_models.py` 164 to 165 and `tests/test_attribution.py` 336.
>    - pytest gave "12 failed, 293 passed, 4 skipped" on Linux and "12 failed, 294 passed, 3 skipped" on Windows, with no errors. The 12 failures are the card's 11 rows plus `test_bucket_takes_each_optional_field`, which the card says also fails at B.
>    - CI run 46985908491 (0f3c69a) passed every step on checks-linux and checks-windows.
>    - The runs of the commits in between (for example 46985669140 of 8399ae0) failed only on the two new `test_probe_step1.py` tests, which wait for commit 90ed31a.
>
> 3. Acceptance: passes.
>    - (1) The seven named test files: "80 passed in 1.67s".
>    - (2) The seven checks: `uv sync` ok, `ruff check` "All checks passed!", `ruff format --check` "188 files already formatted", and the three mypy runs each "Success: no issues found in 58 source files". `pytest` gave "305 passed, 4 skipped in 17.57s". CI at 0f3c69a passed every job.
>    - (3) and (4) Shown under checks 1 and 2.
>    - (5) `uv run python scripts/mutation_check.py` exited 0, printed no `text found` line, and ended "34 of 34 R110 mutants caught, 13 of 13 P0 mutants caught (control excluded)". The corrected cap mutant and the two new I16 mutants were each "caught". I did not rerun it at B; the report's count at B is 11 of 11, so q went up by 2.
>    - (6) `scripts/platform_check.py` ended "7 results, 0 failed".
>    - (7) `grep -n 'cpu_s REAL'` shows line 45 (`workload_raw`, without NOT NULL) and line 50 (`process_raw`, with NOT NULL). `SCHEMA_VERSION: Final = 1` is on line 32.
>    - (8) There is no `or 0.0` in `sampler.py` (`grep -c` printed 0).
>
> 4. Rules: passes.
>    - `pyproject.toml` and `uv.lock` are unchanged, so there is no new dependency.
>    - The three fixed rules are not touched: no process control, no elevation, no network; `restricted_share.py` reads only its file.
>    - Unavailable is never 0: a None reading now gives None in every branch, the gap branch included. Only a None earlier reading credits 0, as I16 and R57 say. The cap skips None.
>    - In `aggregate`, the CPU sum starts at the first reading, and None sorts last in a stable sort (CQ-24).
>    - In the rollup, a None sample adds nothing to `active_s` or the cores histogram, the sum uses `_plus`, and `_cpu_missing` counts as CQ-26 says. `merge` keeps None.
>    - `top` prints `n/a`.
>    - Records are still frozen `Record` subclasses, and `Bucket.cpu_missing` comes after `io_missing`.
>    - Nowhere else in `src/` reads `WorkloadSample.cpu_s` or `Bucket.cpu_s`. The `COALESCE(SUM(cpu_s), 0)` at `raw.py:297` reads `process_raw` and was there at B.
>    - The task adds no gate harness.
>
> 5. Line endings and size: passes. `git ls-files --eol` shows i/lf w/lf for all 16 files. `git diff --numstat` gives 421 insertions and 64 deletions, 485 changed lines, inside the card's estimate of 350 to 520 and under 600. No file is rewritten whole.
>
> 6. Report: passes. The commit message of dbcd49b has every heading of 3.4.1, in order, from "Report P0-W6a-T1" to "Processes stopped".
>    - Its docs/14 lines match the change and replace text that exists in `docs/14-baseline-modules.md` at lines 156, 157, 299, 377 and 401, and they drop the RQ-44 note that nothing produces None yet.
>    - The new line counts match the files at the tip: `models.py` 307, `sampler.py` 175, `rules.py` 343, `raw.py` 368 (unchanged), `rollup.py` 246, and `cli/` 296 lines in 6 modules.
>
> The mutation check's log is at /tmp/claude-1000/-code-submeter-pc-monitor-submeter-pc-monitor-extract/2d40f986-cca0-4aa7-86c0-502d24a94a79/scratchpad/mutation.log.

### Round 2

- Reviewer agent id:
- Date:
- Verdict:
- Reply (word for word):

### Escalated round E

- Builder model and agent id:
- Reviewer agent id:
- Date:
- Verdict:
- Reply (word for word):
