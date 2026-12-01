# Proposal: moving the Submeter collector from Python to Rust

**In short.**

- **What is proposed.** Rewrite one program in Rust: the collector, which reads every process on every tick and writes the raw files. The launcher, the server, the command line and the report stay in Python.
- **When.** One of three cases:
  - **Case A, at gate P0.** Probe 2 shows that the Python collector costs too much, and the owner chooses Rust (decision B2). Only phase 0 has been built by then.
  - **Case B, at gate P2.** The finished Python collector breaks the budget in the owner's 24-hour soak where probe 2 did not, so B2 goes back to the owner with both figures, and the owner chooses Rust. Phases 0 to 2 have been built.
  - **Case C, after version 1, the default.** Version 1 ships in Python, and the Rust collector comes in a later phase of its own, "RS".
- **On the work PC,** a Rust collector would be compiled on that machine by the owner, from the repository's source, following the owner's statement in section 6.2. Whether the work PC takes part in the Rust phase at all is the owner's choice (decision 9).
- **What it would cost.**
  - Case C: 22 builder tasks in 7 waves, that is 22 builder sessions and 53 to 75 agent runs with reviews. The owner gives about 3.5 hours on the personal PC, more if the work PC takes part, plus one 24-hour soak.
  - Case B: 18 tasks in 7 waves, plus 3 Rust tasks in phases 3 and 5.
  - Case A: phase 2 grows from 23 to between 28 and 33 tasks, and one Rust task joins phase 1.
  - Section 8, "Estimate", shows the arithmetic.
- **What the owner is asked.** The 16 decisions of section 8. Six are low-cost changes that version 1 could make now to keep the later rewrite small (decisions 2 and 4 to 8). The rest can wait until the Rust phase starts.
- **Nothing in version 1 changes unless the owner decides so.**

**Status.** A proposal for the owner to review: round 3, revised 2026-12-01 after plan review 005 round 2 (`docs/tasks/plan-review-005.md`).

- It decides nothing.
- It changes no ruling, no gate number, no decision of `docs/PLAN.md` 5.6 and no choice of 5.7. Decision B2 stays the owner's (`docs/PLAN.md:1975`, `:2762-2779`).
- Line references are to `main` at `6583c34`. `docs/STATUS.md` is cited by section and date, because its lines move with every record.

## 1. Scope and sources

**Covered.** Replacing the collector process (component 07, with the providers it runs) by a Rust binary, in cases A, B and C above (section 5).

**The owner's view.** The owner wrote on 2026-11-28, asking how much rework a later move to Rust would be: "How significant would the rework be? I think the Rust option will be essential later, but python should suffice for current needs to build evidence for my new laptop request business case" (`docs/STATUS.md` 7.13, the entry recorded on 2026-12-01 that begins "recorded late, for the Rust proposal"). It is the owner's view, not a decision. B2 stays open and is decided on probe 2.

**Not decided here:**

- B2, or any other decision of plan 5.6.
- C1 or any other choice of 5.7.
- Any gate number.
- R151's decision, "Windows only, with Linux polled and covered by CI" (`docs/review/02-rulings.md:132`), and I12's assumption that Linux runs the psutil provider in version 1 (`:156`).
- The three fixed rules (`AGENTS.md:9-11`).
- Any dependency.
- Whether the work PC takes part.

**Sources.**

- `docs/11-language.md`.
- `docs/PLAN.md`: 8.2 (`:2699-2779`), P0-W6-T2 (`:461-469`), P0.9 and P0.12 (`:2179`, `:2182`), B2 (`:1975`), 10.3 item 2 (`:3436`), 3.6 (`:610`).
- The brief's files on data flow, storage, phases and known limits (`docs/05`, `docs/06`, `docs/15`, `docs/10`); `docs/reference/windows-priorities.md`; `docs/14-baseline-modules.md`.
- `docs/STATUS.md` 7.10, 7.12, 7.13 and 11.

## 2. What moves to Rust and what stays in Python

The brief draws the line: "only the collector is rewritten in Rust and nothing else changes" (`docs/11-language.md:11`). It is also the owner's reason for three separate programs: "I want to be able to replace it with a Rust binary later without touching anything else" (`docs/17-build-prompt.md:63`).

### 2.1 Process by process

| Process | Proposal | Reason |
| --- | --- | --- |
| Collector (P2-W5-T1) | Moves to Rust | The hot path, and the only process the trigger judges (`docs/11-language.md:23-24`) |
| Launcher (`submeter run`, P1) | Stays Python | It runs once per tagged run. B2 is decided at gate P0, before P1 starts, and P1 is built as planned whatever it says: "P1 does not depend on it … a Rust outcome stops P2 only" (`docs/PLAN.md:2764`) |
| Launcher's detached holder | Stays Python in the first step (decision 12) | It waits until its group is empty. Its CPU counts in the budget, which every soak sums over all Submeter processes (P2.1 (2), `docs/PLAN.md:2238`). Its memory does not count, because the 150 MB covers the collector and server only (`docs/17-build-prompt.md:299`). Only P2.1 (6) requires a holder among the processes measured. No figure for a holder exists yet |
| Server (P3) | Stays Python | Analysis, history and report, where Rust gains little (`docs/11-language.md:17`) |
| CLI, `top`, `rules test`, report | Stay Python | Not on the hot path. `top` takes its own snapshots (C1, `docs/PLAN.md:2001`) |

### 2.2 Module by module

| Module (`docs/14-baseline-modules.md`) | Under the proposal |
| --- | --- |
| `providers.base` (`docs/14:235-248`) | Mirrored as Rust provider traits, one for each Python protocol: process, system, group and extended (P2-W1-T1, `docs/PLAN.md:619`). The Python protocols stay for `top`, `doctor` and the fixture recorder |
| `providers.psutil_provider` (`docs/14:250-273`) | Stays Python for `top` and the recorder. The Rust collector needs a Windows fallback for a failed bulk call and a Linux process reader of its own. Whether a Rust crate could do psutil's job is to verify (K-R8) |
| Windows bulk, system counters, command lines, Job Object reads, GPU (P2-W2-T1, P2-W2-T3, P2-W3-T4, P3-W1-T3, P5-W1-T2, P5-W1-T3) | Rewritten for the collector. Kept in Python too where `top` or `doctor` needs them (`docs/PLAN.md:2779`) |
| `collector.sampler`, `cadence`, `guard` (`docs/14:275-295`) | Rewritten. Not kept in Python once the Python collector is retired (decision 13) |
| `attribution.rules`, `reconcile` (`docs/14:297-320`) | Rewritten for the collector. Python keeps the matcher for `rules test` (P3-W3-T4) and `top`, so there are two implementations (`docs/PLAN.md:2777`) |
| `privacy.redact` (`docs/14:216-233`) | Rewritten for the collector. Python keeps it for `rules test` and the other programs' logs |
| `store.raw` (`docs/14:345-369`) | The writer is rewritten. Every reader stays Python: the server, `why`, the report and the soak checker (`docs/05-data-flow.md:46-47`) |
| `store.files`, `control`, `logs`, `runs` | The collector's part is rewritten in Rust: its paths, its lock and pid file, its stop file, its logs, its 7-day cap, and reading live run files |
| `core.config` | Not rewritten, if the collector takes validated settings from Python (decision 8) |

### 2.3 What crosses the boundary

The brief says collector and server "share nothing but the database schema" (`docs/11-language.md:11`). More than the schema crosses, and each item below is a contract (section 3).

- **Out:**
  - the raw day files with `-wal` and `-shm`, and their `event` rows (`docs/06-storage.md:13`, `:57`);
  - the collector's logs (`:18`);
  - its lock file and `NAME.pid` (`:19`; `src/submeter/store/files.py:201-275`);
  - removing `control/stop-collector` on a clean exit (`:53`);
  - the tick log under `SUBMETER_TICK_LOG` (`docs/PLAN.md:781`);
  - its exit codes.
- **In:**
  - `submeter.toml` and `rules.toml`, read at start only;
  - live run files, which hold the holders' pids and start stamps (`docs/06-storage.md:16`);
  - the server's pid file. Together with the holder pids from the run files, it gives `self_pids` (`docs/PLAN.md:781`). Holders have no pid files;
  - `control/stop-collector`;
  - `SUBMETER_HOME` and `SUBMETER_TICK_LOG`;
  - the Job Objects that run files name (P3-W2-T4).
- **Shared meaning, not files:** redaction and the attribution rules. `top` and `rules test` apply them in Python to the same processes the collector stores.

## 3. The contract a Rust collector must meet

"Pinned by" lists the tests and gate items that fix each item. "Missing" says what a second implementation could not be checked against today. Most existing tests call Python functions, so they pin the code, not the contract.

| # | Item | Specified at | Pinned by | Missing |
| --- | --- | --- | --- | --- |
| 1 | Raw schema and version: eight tables, `schema_version` in `meta`, a same-day second file, readers that accept every version on disk | `docs/06-storage.md:41`, `:125`; `docs/13-build-list.md:37`; `src/submeter/store/raw.py:33-57`; P2-W3-T1 (`docs/PLAN.md:695`) | the five tests of `tests/test_raw.py`; P2-W3-T1's round trips; P2-W5-T4's checker against a `RawFile`-written file (`:812`) | A language-neutral DDL: `docs/06-storage.md:45` makes `raw.py` the source. No test reads a file another writer wrote |
| 2 | Exact sums and change suppression: a row past `cpu_points` (0.5%), past `memory_step` (8 MiB) or after 60 s held; a flush before each UTC hour, at exit and at close; a keyframe at open and every 600 s; a gap batch written in full | `raw.py:1-8`, `:151-172`, `:297-345`; `docs/14:353-356` | `test_raw_file_keeps_sums_exact_and_secrets_out`; `test_a_quiet_process_gets_a_row_each_minute_and_none_crosses_an_hour`; P0-W6-T1 (`docs/PLAN.md:456`); P2.2 | The rows themselves. Sums can be exact while rows differ, which changes P2.8's bytes per tick and the leak check's input |
| 3 | `ProcessKey`: pid plus an integer start stamp | `AGENTS.md:41`; P0-W4-T1 (`docs/PLAN.md:409-410`); K20 (`:2809`) | P0-W4-T1's CreateTime test on CI-W; P2-W2-T1's equal keys (`:653`); `test_sampler_deltas_new_processes_and_pid_reuse` | A test that Rust's key equals Python's for one live process (RS-W3-T1, RS-W3-T3) |
| 4 | Cumulative counters, with deltas only in the sampler | `AGENTS.md:42`; `docs/05-data-flow.md:27-29`, `:43` | P2-W3-T3: equal totals at 2 s and 5 s (`docs/PLAN.md:716`) | Rust unit tests, and the replay of item 2 |
| 5 | Gap rule and awake seconds | `docs/05-data-flow.md:43`; P2-W1-T2 (`docs/PLAN.md:629`) | the gap tests of `tests/test_sampler.py`; P2.6 (5) and (6) | Cases as data (decision 2) |
| 6 | Redaction before storage | `AGENTS.md:43`; `docs/05-data-flow.md:44`; `docs/08-configuration.md:102`; `src/submeter/privacy/redact.py` | the five tests of `tests/test_privacy.py`; P2-W4-T1's log test; P2.7's canary scan (`docs/PLAN.md:2244`) | Cases as data. The dialect of user patterns (`docs/08:102` names none; `redact.py:27-29` uses look-around). P2.7 reads bytes and carries over |
| 7 | Unavailable, never zero | `AGENTS.md:47`; `docs/06-storage.md:123-125` | `test_a_group_polling_never_saw_reports_its_io_and_memory_unavailable`; `test_windows_threads_are_unavailable`; P2-W3-T1's None round trips | Golden rows would show a 0 written for a NULL |
| 8 | Attribution order, glob matching on lower-cased names, older-parent links, seeding | `docs/05-data-flow.md:44`; `docs/08-configuration.md:207`; `docs/14:305-313`; `src/submeter/attribution/rules.py:83-97` | the nine tests of `tests/test_attribution.py`; P2-W2-T4, P3-W2-T4, P3-W3-T4 | Cases as data. Python's `fnmatch` and `str.lower` set the glob and case rules. A rule's `cmdline` is a user-written regular expression in Python's dialect (`rules.py:45-46`, `:76`, `:93`), and `docs/08:207` names no dialect |
| 9 | Reconciliation: six terms within 2%; not seen by polling at least −2% | P2-W2-T4 (`docs/PLAN.md:682`) | P2.3, P2.4; P2-W6-T4's replay (`:854`) | Nothing. A Rust replay is RS-W6-T1 |
| 10 | Guard and cadence | `docs/08-configuration.md:56-70`; P2-W3-T2 (`docs/PLAN.md:705`) | P2-W3-T2's injected-cost test; P2.1 and P2.6, which measure from outside | Rust unit tests of the same cases |
| 11 | One writer per file; the collector writes only its own files | `AGENTS.md:46`; `docs/06-storage.md:9-19` | P2-W5-T1's loop test; P2.7 | A test of every path the collector created (decision 5) |
| 12 | Lock and pid file: one byte at offset 0 (`msvcrt.locking` on Windows, `fcntl.flock` on Linux); `NAME.pid` holds the pid and the integer stamp | `files.py:163-196`, `:231-232`; `docs/reference/windows-priorities.md:33-44`; P0-W4-T1 (`docs/PLAN.md:410`) | `tests/test_files.py`: `test_file_map_names_expiry_and_lock`, `test_the_windows_lock_makes_the_calls_windows_expects`, `test_holder_names_only_the_live_holder_of_a_held_lock`, `test_acquire_waits_for_a_lock_freed_late` | A cross-language test: Python's `holder()` names the Rust collector. Which Win32 call collides with `msvcrt.locking` is to verify |
| 13 | Settings read at start; refused, never clamped; exit 2 for a bad file | `AGENTS.md:45`; `docs/08-configuration.md:116`; P0-W4-T2 | `tests/test_config.py` | The collector's exit codes, which no document gives; and whether Rust validates settings itself (decision 8) |
| 14 | Event rows; start-event digests | `docs/06-storage.md:57`, `:129`; P2-W1-T1 (`docs/PLAN.md:619`) | P2-W1-T1's and P2-W5-T1's tests | The bytes of `event.detail`, and what each digest covers. If they follow Pydantic's output, every switch of collector starts a false epoch |
| 15 | Undecodable text stored escaped | `docs/14:361`; `raw.py:60-62` | `test_undecodable_text_and_a_failed_write_do_not_stop_later_writes` | The rule in byte terms. Today it is Python's `backslashreplace` of a lone surrogate |
| 16 | Crash safety; the kill test's tick log | `docs/06-storage.md:39-40`; `raw.py:84-88`; P2-W5-T1 | P2-W6-T1 and P2.5, from outside | `tests/test_kill.py` pointed at the binary (RS-W5-T3) |
| 17 | The three fixed rules | `AGENTS.md:9-11` | `tests/test_fixed_rules.py` (`docs/PLAN.md:397`); P1.12's grep; 0 sockets in every soak (P2.1 (5), P2.6 (7)); no elevated token, judged in the owner's soaks only (P2.6 (7)), because CI-W records it but cannot judge it (P2.1 (7), `docs/PLAN.md:2238`) | `test_fixed_rules.py` reads Python's `ast` and `pyproject.toml`. It cannot see Rust source, `Cargo.toml` or a manifest in the binary. A Rust check is needed (RS-W0-T1) |

## 4. What version 1 can do now to keep the rewrite contained

Sizes are plan 3.1's (`docs/PLAN.md:228`). Where a new task can go:

- **P2** has its only spare builder place in P2-W1, and "Any unplanned task in P2 needs a wave of its own" (`:3304`).
- **P3** has one spare place, in P3-W6 (`:1100`). **P4-W4** has two (`:1268`) and **P5-W4** three (`:1426`).
- An extra wave counts towards stop rule 9: no more than two beyond a phase's plan (`prompts/02-orchestration-prompt.md:63`).

Every row is a recommendation for section 8. None is made.

| # | Measure | In the plan now? | Cost, and where it fits |
| --- | --- | --- | --- |
| V1 | A test that lists every path the collector created against the documented set | The outputs are documented (`docs/05-data-flow.md:5`; `tests/test_layers.py:64-71`); the test is not | About 30 lines in P2-W5-T1's card and test file. No new task (decision 5) |
| V2 | The collector is started by executable path, never by import | Yes: console script (`docs/PLAN.md:780`), scheduled task (C2), soak monitor by pid file (P2-W5-T4) | None |
| V3 | Conformance cases as data (JSON Lines under `tests/fixtures/conformance/`): redaction, attribution, the gap rule, raw-writer rows | No | One M task, test-only, in P3-W6's spare place. No overlap with P3-W6's Owns lines (`docs/PLAN.md:1105`, `:1115`, `:1125`) and no extra wave (decision 2) |
| V4 | Golden raw rows for each recorded fixture | Partly: `expected.json` holds workload CPU and the six terms (`docs/PLAN.md:758`, `:854`) | Recommended at Rust-phase entry, not in version 1 (decision 3) |
| V5 | The raw DDL written into `docs/06-storage.md` as the specification, with a test that `raw.py` matches it | No; the plan does this for the history file only (P3-W1-T1) | Folded into P2-W3-T1 (L already, so at risk of passing L): about 40 lines of doc and a 20-line test. Or an S task in an extra P2 wave after P2-W6 (decision 4) |
| V6 | No Python-only encodings in files: (a) integer stamps; (b) the escape rule in byte terms; (c) `event.detail` as JSON with documented fields; (d) digests over file bytes | (a) yes, P0-W4-T1 (`docs/PLAN.md:409-410`); (b) to (d) no | Wording in the cards of P2-W1-T1 and P2-W3-T1, and a paragraph in `docs/06` (decision 4) |
| V7 | The collector's interface written down: no arguments, its environment variables, and exit codes (proposed: 0 for a clean stop; 2 for refused settings, as `docs/08:116`; one code for "already running") | No | Wording and one test in P2-W5-T1, about 30 lines (decision 4) |
| V8 | One regular-expression dialect, the subset both Python's `re` and a Rust engine accept, for `redact_patterns` (`docs/08:102`) and rule `cmdline` (`docs/08:207`), with `_SECRET_NAME` rewritten without look-around | No | A brief change at two lines, and an S task in a P4-W4 spare place. It owns `redact.py`, `rules.py`, `tests/test_privacy.py`, `tests/test_attribution.py`, `docs/08-configuration.md` and the conformance files it extends (decision 7) |
| V9 | The soak monitor records user and kernel CPU apart | Probe 2 does (P0.9); the monitor records "CPU times" (`docs/PLAN.md:811`) | Wording in P2-W5-T4 and one CSV column (decision 6) |
| V10 | The collector gets validated settings and rules as JSON: it starts `submeter config show --json` (planned, P1-W1-T1, `docs/PLAN.md:504`) and a new `submeter rules show --json` as child processes and reads their output through a pipe. `daemon start` and `install` pass it the absolute path of the `submeter` executable, resolved by Python, so that it never searches `PATH` | Partly: `config show --json` is planned | An S task in the other P4-W4 spare place, owning `src/submeter/cli/rules.py` and `tests/test_cli_rules.py`. The path hand-over is RS-W5-T2's. No file is written, so the one-writer rule is untouched (decision 8). It departs from "files are the only channel" (section 9, item 10) |

If decisions 7 and 8 are both taken, they fill both P4-W4 places, and decision 9's early option has only P5-W4 left.

## 5. Three cases

### 5.1 At a glance

| | Case A: Rust at gate P0 | Case B: Rust at gate P2 | Case C: Rust after version 1 |
| --- | --- | --- | --- |
| **What starts it** | Probe 2 fires the trigger and the owner chooses Rust (`docs/PLAN.md:2766-2774`) | "if the version 1 collector breaks the budget in the owner's 24-hour soak (P2.6) where the prototype did not, B2 goes back to the owner with both figures" (`docs/PLAN.md:2764`), and the owner chooses Rust | Version 1 ships in Python, and the owner starts phase RS |
| **Built by then** | P0 only. P1 goes on as planned | P0 to P2 in Python: the whole collector, the providers, the raw store, the soak tools, the kill test and P2-O1's fixtures | All of version 1, P0 to P5 |
| **Rust work** | P2 planned again around Rust: 28 to 33 tasks in place of 23 (5.2) | Phase RS without its P3 and P5 parts: 18 tasks in 7 waves, before P3. Then 3 Rust tasks in P3 and P5 (5.3) | Phase RS in full: 22 tasks in 7 waves (5.4) |
| **Where RS-W0-T1 goes** | P1-W3's spare places (P1-W3 has 1 builder; its task owns `tests/test_gate_p1.py` and `tests/data/page.html`, which do not overlap). RS-O1 runs at gate P1, before the replanned P2 is approved | RS-W0, the first wave of the inserted phase | RS-W0 |
| **What is easier** | Nothing exists to compare against; correctness rests on conformance cases and fixtures | A finished Python collector to compare against, as in case C | The same, with everything settled |

The other option the brief gives, longer default intervals (`docs/PLAN.md:2769-2770`), is open in cases A and B, and V9's split shows which option fits (section 7, K-R7).

### 5.2 Case A: the trigger fires at gate P0

Plan 8.2 sets the response: the build stops before P2, P1 goes on, and P2 is planned again (`docs/PLAN.md:2764`, `:2774-2779`). A fire on either machine stops it (`docs/STATUS.md` 7.12, the owner's answers of 2026-11-28). The points below extend 8.2's checklist; they do not repeat it.

1. **Read P0.9's split first** (K-R7). If kernel time alone is over 50 ms per tick at 300 processes, Rust cannot bring the collector inside the idle limit.
2. **Order of work.** RS-W0-T1 runs in P1-W3's spare place, and RS-O1 at gate P1, both before the replanned P2 is approved. This costs:
   - one L task in P1;
   - the toolchain and crate approvals at gate P0;
   - `AGENTS.md`'s rewording (decision 14) at gate P0, with a new lead session (`docs/PLAN.md:3322`), because a Rust crate and CI job then exist in version 1.
3. **Linux.** A Rust collector on Linux departs from I12's assumption (`docs/review/02-rulings.md:156`; section 9, item 6). Keeping the Python collector on Linux breaks "Linux must work from the same code" (`AGENTS.md:3`; section 9, item 7).
4. **The bulk fallback** in Rust: written in Rust, or the Python collector (decision 13).
5. **Contract items 1, 2, 6, 8 and 12 to 15** become card text, and V3 and V5 to V8 become P2 tasks or card text.
6. **The fixture recorder** (P2-W4-T3) records Rust readings through the binary's standard output, and the Python tool anonymises them before anything is written (`AGENTS.md:44`).
7. **The soak monitor** (`docs/PLAN.md:811`) gets a case for a native binary from the start.
8. **The count, from plan 8.2's own list** (`docs/PLAN.md:2779`):

| Step | C1 kept | C1 overturned |
| --- | ---: | ---: |
| P2 tasks today | 23 | 23 |
| Rewritten one for one: P2-W2-T4, P2-W3-T2, P2-W3-T3, P2-W4-T4, P2-W5-T1. The sampler part of P2-W1-T2 and the reconciliation part of P2-W4-T2 fold into the Rust tasks for P2-W3-T3 and P2-W2-T4; the Python tasks stay for their other parts | +0 | +0 |
| The providers P2-W2-T1, P2-W2-T2, P2-W2-T3 and P2-W3-T4: "kept in Python as well only if C1 stands" | +4 (Python kept, Rust added) | +0 (replaced) |
| Added for Rust: conformance cases and golden rows; Rust records, provider traits and settings intake; Rust redaction; the Rust raw writer (P2-W3-T1 still builds the Python schema and readers); Rust Linux system counters; finding the binary | +6 | +6 |
| **P2 tasks** | **33** | **29** |
| Waves at the cap of 4, at least | 33 ÷ 4 = 8.25, so 9 | 29 ÷ 4 = 7.25, so 8 |
| If Linux keeps the Python collector: no Rust Linux reader, no Rust Linux counters | 33 − 2 = 31, at least 8 waves | 29 − 1 = 28 (P2-W2-T2 stays Python, as in the replaced count), at least 7 waves |

So P2 has 28 to 33 tasks in at least 7 to 9 waves, against 23 tasks in 6 waves now, and one more task if the timing spike is taken (decision 16). RS-W0-T1 in P1 comes on top. Because P2 is planned again, the new plan sets its own wave count, and stop rule 9 counts from that.

### 5.3 Case B: B2 comes back at gate P2

The second decision point of plan 8.2 (`docs/PLAN.md:2764`): P2.6's 24-hour soak shows the version 1 collector over the budget where probe 2's prototype was inside it, and B2 goes back to the owner with both figures. V9 (decision 6) is what lets the owner see then whether user or kernel time grew.

- **If the owner chooses Rust,** phase RS runs between P2 and P3, as a replanned phase approved by the owner. It runs without its P3 and P5 parts: RS-W4-T2 (Job Object reads), RS-W4-T3 and RS-W4-T4 (GPU), and RS-W5-T1 (wiring them in). That leaves 22 − 4 = 18 tasks (9 M and 9 L) in the same 7 waves, RS-W4 holding the program alone.
- **Afterwards,** P3-W2-T4 and P5-W2-T2, which own the collector loop, are written in Rust. A Rust Job Object reader joins P3 and two Rust GPU readers join P5: 3 tasks. P3-W1 and P5-W1 are full, so each of P3 and P5 needs one extra wave, within stop rule 9's two.
- **RS.3's replay** covers P2-O1's fixtures only, since P5-O1 has not recorded yet.

### 5.4 Case C: version 1 ships in Python, and phase RS follows

**Entry condition.** All of these hold:

- Gate P5 is approved (rows D1 to D18 of plan 1.2).
- The owner has approved the toolchain, the crate list, how crates reach the work PC, and whether the work PC takes part (decisions 9 and 10).
- RS-O1 has run on the personal PC, and on the work PC if the owner has chosen to include it.

**Ids, sizes and OS** follow plan 3.1 (`docs/PLAN.md:226-229`).

**Where the code lives.** The crate lives in `collector-rs/`, outside the wheel and outside `tests/test_layers.py`. RS-W0-T1 writes `Cargo.toml` with every approved crate, and `src/lib.rs`, `src/win/mod.rs` and `src/linux/mod.rs` with a `mod` line and an empty file for every module. Later tasks then own only their own files. The aim, no shared file inside a wave, is the same as plan choice C8's (`docs/PLAN.md:2008`), which registers CLI commands by discovery; the device is different.

**Running Rust from Python tests.** A Python test that needs Rust output runs a small Cargo example, under `collector-rs/examples/`, that its own task owns. Cargo finds examples without a `Cargo.toml` entry (to verify). The Python checks job therefore needs the Rust toolchain, which RS-W0-T1 installs.

**Wave RS-W0 (1 builder)**

| Task | What | Owns | Tests first | Size | OS |
| --- | --- | --- | --- | --- | --- |
| RS-W0-T1 | Crate scaffold with every approved crate and every stub module; a probe binary (one bulk snapshot on Windows, one `/proc` read on Linux, printing the count and its own private bytes); the Rust steps in both CI jobs; the Rust fixed-rule check; RS-O1's procedure | `collector-rs/Cargo.toml`, `collector-rs/Cargo.lock`, `collector-rs/rust-toolchain.toml`, `collector-rs/src/` (stubs and `src/bin/probe.rs`), `collector-rs/tests/fixed_rules.rs`, `.github/workflows/ci.yml`, `tests/test_project.py`, `docs/rust/rs-o1-procedure.md` | `ci.yml` read as text has the Rust steps on both runners. The fixed-rule check fails on a planted `TerminateProcess`, `SetPriorityClass`, `std::net`, a network crate, or a manifest asking for `requireAdministrator`, and passes on the scaffold. The probe's output parser is tested on a recorded line | L | either (both runners) |

**RS-O1 · Owner: install, build and run** (after RS-W0, at a commit the lead names)

- **Personal PC, always.** As the standard user, following RS-W0-T1's procedure:
  1. install the approved toolchain (6.1);
  2. fetch the crates, or use the vendored copy (decision 10);
  3. build the probe from the repository's source at the named commit;
  4. run it.

  It is the machine of record: each step's output, any elevation prompt, the build time, and the probe's private bytes and count are pushed on `owner/RS-O1`.
- **Work PC, if the owner has chosen to include the work PC** (decision 9). The same four steps, with one word for each: "installed", "fetched", "built" and "runs", or "failed" at the step where it stopped. The binary and every output stay on the work PC; nothing is committed or pushed from it (`docs/STATUS.md` 7.10, the owner's answers of 2026-11-28).
- **On either machine,** a request to elevate, or a block, warning or prompt from security software, ends the run at that step. It is never clicked through or worked round (stop rules 4 and 5, `prompts/02-orchestration-prompt.md:58-59`), and the owner reports it for a ruling.
- **Time:** about 1 hour on each machine that takes part (an estimate).

**Wave RS-W1 (3 builders)**

| Task | What | Owns | Tests first | Size | OS |
| --- | --- | --- | --- | --- | --- |
| RS-W1-T1 | Raw-file comparison tool: table by table, key sets and values (integers exact; REAL under RS.3's rule) | `tests/tools/raw_compare.py`, `tests/test_raw_compare.py` | Two files from one batch sequence compare equal; a changed, missing or added row is reported with table and key; a REAL value 1 ulp off passes and one 1e-6 relative off fails | M | either |
| RS-W1-T2 | Conformance cases (V3), if version 1 did not build them; golden raw rows (V4) from version 1's writer, in a builder-owned folder | `tests/fixtures/conformance/`, `tests/fixtures/golden/`, `tests/tools/golden_rows.py`, `tests/test_conformance.py` | Every case and golden file passes against version 1's Python; a planted wrong expectation fails | M | either |
| RS-W1-T3 | Rust records; the provider traits for process, system, group and extended providers; the settings and rules intake from V10's JSON | `collector-rs/src/model.rs`, `collector-rs/src/provider.rs`, `collector-rs/src/settings.rs`, `collector-rs/tests/model.rs` | The JSON of `examples/submeter.toml` and `examples/rules.toml` parses; an unknown field is refused, as `Record` does (`AGENTS.md:40`); a fake implements each trait | L | either |

**Wave RS-W2 (4 builders).** Each task depends on RS-W1-T3's types and reads RS-W1-T2's cases.

| Task | What | Owns | Tests first | Size | OS |
| --- | --- | --- | --- | --- | --- |
| RS-W2-T1 | Redaction | `collector-rs/src/redact.rs`, `collector-rs/tests/redact.rs` | Every redaction case | M | either |
| RS-W2-T2 | Rules, attribution and `aggregate`, and `reconcile` given deltas | `collector-rs/src/attribution.rs`, `collector-rs/tests/attribution.rs` | Every attribution case; the six terms for the deltas the cases give. The check against `expected.json` is RS-W6-T1's | L | either |
| RS-W2-T3 | Raw writer: schema v1, change suppression, keyframes, hour flush, undo on a failed write, escapes, events; an example that writes a raw file from the raw-writer cases | `collector-rs/src/raw.rs`, `collector-rs/tests/raw.rs`, `collector-rs/examples/raw_from_cases.rs`, `tests/test_rust_raw.py` | The example's file gives the golden rows (RS-W1-T1); Python's readers and the soak checker read it; `PRAGMA integrity_check` ok | L | either |
| RS-W2-T4 | Sampler, gap rule, awake seconds, anchored stamps, cadence and guard | `collector-rs/src/sampler.rs`, `collector-rs/src/cadence.rs`, `collector-rs/tests/sampler.rs` | The gap cases; P2-W3-T2's injected 95 ms tick; P2-W4-T4's clock-step cases under B8 | L | either |

**Wave RS-W3 (4 builders).** Each implements one of RS-W1-T3's traits.

| Task | What | Owns | Tests first | Size | OS |
| --- | --- | --- | --- | --- | --- |
| RS-W3-T1 | Windows bulk provider, command lines with limited access, USS, a per-process fallback; an example printing a process's key | `collector-rs/src/win/bulk.rs`, `collector-rs/src/win/cmdline.rs`, `collector-rs/tests/win_bulk.rs`, `collector-rs/examples/print_key_windows.rs`, `tests/test_rust_keys_windows.py` | P2-W2-T1's synthetic buffer with size and offset checks; on CI-W the example's key for the test's own process equals Python's; the access mask is PROCESS_QUERY_LIMITED_INFORMATION | L | Windows (CI-W) |
| RS-W3-T2 | Windows system counters (PDH) and `SystemInfo` | `collector-rs/src/win/system.rs`, `collector-rs/tests/win_system.rs` | P2-W2-T3's cases, with B4's rule | L | Windows (CI-W) |
| RS-W3-T3 | Linux process reader: CPU, memory, I/O, command line, PF_KTHREAD, child time, start ticks, `boot_id`; an example printing a process's key | `collector-rs/src/linux/process.rs`, `collector-rs/tests/linux_process.rs`, `collector-rs/examples/print_key_linux.rs`, `tests/test_rust_keys_linux.py` | P2-W2-T2's Linux cases on fixtures; R40's reaped child; on CI-L the example's key equals Python's | L | Linux (CI-L) |
| RS-W3-T4 | Linux system counters: per-core busy and idle from `/proc/stat`, available memory from `/proc/meminfo`, irq and softirq, on-battery, and cgroup reads if B5 keeps R60. These fill `system_raw`'s NOT NULL `cpu_busy_s` and `memory_available_bytes` (`raw.py:53-55`) | `collector-rs/src/linux/system.rs`, `collector-rs/tests/linux_system.rs` | Fixture readings give the values psutil gives for the same fixture; P2-W4-T2's Linux cases | M | Linux (CI-L) |

**Wave RS-W4 (4 builders)**

| Task | What | Owns | Tests first | Size | OS |
| --- | --- | --- | --- | --- | --- |
| RS-W4-T1 | The collector program with the process and system providers: lock and pid file compatible with `holder()`, stop file, logs without command lines, the 7-day cap, events, exit codes (V7), the tick log with each tick's CPU and raw-store write time for RS.5, and a replay mode that takes fixture JSON Lines in place of providers | `collector-rs/src/main.rs`, `collector-rs/src/program.rs`, `tests/test_rust_collector.py` | P2-W5-T1's loop cases driven from Python against the binary; `holder()` names it; V1's path list; the tick log's fields | L | either |
| RS-W4-T2 | Job Object reads for live groups (reads only, never SetInformationJobObject) | `collector-rs/src/win/job.rs`, `collector-rs/tests/win_job.rs` | P3-W1-T3's cases | M | Windows (CI-W) |
| RS-W4-T3 | Windows GPU load and adapter VRAM | `collector-rs/src/win/gpu.rs`, `collector-rs/tests/win_gpu.rs` | P5-W1-T2's fixture cases | L | Windows (CI-W) |
| RS-W4-T4 | Linux GPU load | `collector-rs/src/linux/gpu.rs`, `collector-rs/tests/linux_gpu.rs` | P5-W1-T3's fixture cases | L | Linux (CI-L) |

**Wave RS-W5 (4 builders)**

| Task | What | Owns | Tests first | Size | OS |
| --- | --- | --- | --- | --- | --- |
| RS-W5-T1 | The program reads live groups and the GPU providers, as P3-W2-T4 and P5-W2-T2 do for Python (`docs/PLAN.md:963`, `:1365`) | `collector-rs/src/program.rs`, `collector-rs/tests/program_groups.rs`, `tests/test_rust_collector.py` | P3-W2-T4's and P5-W2-T2's loop cases, with fake group and GPU providers | M | either |
| RS-W5-T2 | Finding and starting the binary: a `FileMap` path, the `collector.implementation` setting, `daemon install` and `start` passing the `submeter` path (V10), and a `doctor` row (decision 11) | `src/submeter/store/files.py`, `src/submeter/core/config.py`, `src/submeter/cli/daemon.py`, `src/submeter/cli/doctor.py`, `tests/test_files.py`, `tests/test_config.py`, `tests/test_cli_daemon.py`, `tests/test_cli_doctor.py`, `docs/08-configuration.md` | An unknown value of the setting is refused with the allowed values; `daemon install` registers the binary when "rust" is chosen; `doctor` names the collector that ran | M | either |
| RS-W5-T3 | The soak, the soak tools and the kill test with the binary. The soak driver takes the collector's path as an option (`--collector`), not through RS-W5-T2's setting from the same wave. The monitor finds a native process from its pid file | `.github/workflows/soak.yml`, `tests/tools/soak_schedule.py`, `tests/test_soak_workflow.py`, `tests/tools/soak/`, `tests/test_soak_tools.py`, `tests/test_kill.py` | The monitor finds a native collector from its pid file; the kill test's 3-trial variant passes against the binary on both runners | M | either |
| RS-W5-T4 | The RS.5 cost probe: P0.9's runs with the Rust collector in fixed mode at 2 s and 5 s, at the machine's count and with 150 extra idle processes; per tick, CPU with user and kernel time apart (GetProcessTimes on its pid) and the raw store's share from the tick log; private bytes every 10 s; the 300-process figure from two points | `scripts/probes/rust_collector_cost.py`, `tests/test_probe_rust_cost.py` | The two-point derivation and the trigger decision from recorded figures, as P0-W6-T2's tests do; a 3-tick smoke run on each runner | M | either |

**Wave RS-W6 (2 builders)**

| Task | What | Owns | Tests first | Size | OS |
| --- | --- | --- | --- | --- | --- |
| RS-W6-T1 | End-to-end replay, and the gate-RS harness under plan 6.2's contract (`test_rs_<k>_…`, each writing `RS.<k>.json`) | `tests/test_rust_replay.py`, `tests/test_gate_rs.py` | Each fixture of P2-O1 and P5-O1, through RS-W4-T1's replay mode, gives `expected.json` and the golden rows under RS.3's rule | M | either |
| RS-W6-T2 | The RS.7 side-by-side tool: two raw folders compared per workload over 10-minute windows | `tests/tools/side_by_side.py`, `tests/test_side_by_side.py` | Two synthetic raw folders written with `RawFile` agree within RS.7's bound; one workload moved by 3% fails | M | either |

**Ownership and order check.**

| Wave | Every path it owns | Earlier work it uses |
| --- | --- | --- |
| RS-W0 | T1: `collector-rs/Cargo.toml`, `Cargo.lock`, `rust-toolchain.toml`, `src/` (stubs, `src/bin/probe.rs`), `tests/fixed_rules.rs`; `.github/workflows/ci.yml`; `tests/test_project.py`; `docs/rust/rs-o1-procedure.md` | version 1 |
| RS-W1 | T1: `tests/tools/raw_compare.py`, `tests/test_raw_compare.py`. T2: `tests/fixtures/conformance/`, `tests/fixtures/golden/`, `tests/tools/golden_rows.py`, `tests/test_conformance.py`. T3: `src/model.rs`, `src/provider.rs`, `src/settings.rs`, `tests/model.rs` | RS-W0 |
| RS-W2 | T1: `src/redact.rs`, `tests/redact.rs`. T2: `src/attribution.rs`, `tests/attribution.rs`. T3: `src/raw.rs`, `tests/raw.rs`, `examples/raw_from_cases.rs`, `tests/test_rust_raw.py`. T4: `src/sampler.rs`, `src/cadence.rs`, `tests/sampler.rs` | RS-W1 |
| RS-W3 | T1: `src/win/bulk.rs`, `src/win/cmdline.rs`, `tests/win_bulk.rs`, `examples/print_key_windows.rs`, `tests/test_rust_keys_windows.py`. T2: `src/win/system.rs`, `tests/win_system.rs`. T3: `src/linux/process.rs`, `tests/linux_process.rs`, `examples/print_key_linux.rs`, `tests/test_rust_keys_linux.py`. T4: `src/linux/system.rs`, `tests/linux_system.rs` | RS-W1-T3 |
| RS-W4 | T1: `src/main.rs`, `src/program.rs`, `tests/test_rust_collector.py`. T2: `src/win/job.rs`, `tests/win_job.rs`. T3: `src/win/gpu.rs`, `tests/win_gpu.rs`. T4: `src/linux/gpu.rs`, `tests/linux_gpu.rs` | RS-W2, RS-W3 (T1); RS-W1-T3 (T2 to T4) |
| RS-W5 | T1: `src/program.rs`, `tests/program_groups.rs`, `tests/test_rust_collector.py`. T2: the nine Python paths of its row. T3: the six soak and kill paths of its row. T4: `scripts/probes/rust_collector_cost.py`, `tests/test_probe_rust_cost.py` | RS-W4 |
| RS-W6 | T1: `tests/test_rust_replay.py`, `tests/test_gate_rs.py`. T2: `tests/tools/side_by_side.py`, `tests/test_side_by_side.py` | RS-W5-T1 (T1); none beyond `RawFile` (T2) |

Paths under `collector-rs/` are shortened here. No path has two owners in one wave, and no task uses work of its own wave or a later one.

**Owner tasks after RS-W6**

- **RS-O2 · Measurements and soak.**
  - On the personal PC, with a binary built there at the gate commit: RS-W5-T4's probe (about 80 minutes, as P0.9), then P2-O2's 24-hour soak with one sleep through RS-W5-T3's tools.
  - If the owner has chosen to include the work PC in RS-O2 (decision 9): the owner builds there at the same commit, runs the probe, and gives the trigger word.
  - About 2 hours on the personal PC, 24 hours elapsed, and about 2 hours on the work PC if it takes part.
- **RS-O3 · Side by side.**
  - Both collectors run for 2 hours on the personal PC under P2-W6-T2's load schedule. Each has its own `SUBMETER_HOME`, so each file keeps one writer.
  - RS-W6-T2's tool compares them. The run judges agreement, not the budget.
  - About 30 minutes attended.

**Gate RS.** Every number is a plan gate number except RS.3's tolerance and RS.7's bound, which are proposed here and are the owner's to set.

| Item | Pass criterion | Where |
| --- | --- | --- |
| RS.1 | `ci.yml` concludes `success` on both runners: the seven Python checks and the Rust steps (format, lint, test, fixed-rule check) | CI-W, CI-L |
| RS.2 | Every conformance case passes in both languages: 0 failures, 0 skips | CI-W, CI-L |
| RS.3 | For every fixture of P2-O1 and P5-O1, the Rust replay matches `expected.json` and the golden rows: the same key set in every table, integers equal, and REAL values within 1e-9 × max(1, \|expected\|) (proposed) | CI-W, CI-L |
| RS.4 | Python's raw readers, the server's rollup, `why` and the soak checker read a Rust-written file with the same results as for a Python-written one; `PRAGMA integrity_check` ok | CI-W, CI-L |
| RS.5 | RS-W5-T4's probe on the personal PC: with the bulk provider at 300 processes, at most 60 ms of CPU per tick at 2 s, 50 ms at 5 s, and 83,886,080 private bytes. Reported beside P0-O2's and P2-O2's Python figures, with user and kernel time apart. **If the owner has chosen to include the work PC in RS-O2,** its trigger word is recorded too, and a fired word stops for the owner's ruling, as at P0 (proposed by analogy with `docs/STATUS.md` 7.12). **Without it,** RS.5 is judged on the personal PC alone, and the gate shows nothing about the work PC | Owner (RS-O2) |
| RS.6 | P2.1, P2.2, P2.3, P2.5, P2.6 and P2.7 run again unchanged with the Rust collector, through RS-W5-T3's soak and kill test | CI-W, CI-L, Owner |
| RS.7 | Side by side: for each workload over 1 CPU-s in a 10-minute window, the two collectors agree within max(2%, 0.1 CPU-s) (proposed); the P2.2 burners stay within P2.2's bound in both | Owner (RS-O3) |
| RS.8 | Fixed rules: RS.1's fixed-rule check; 0 sockets at every soak sample; no elevated token at every sample of the owner's soak (P2.6 (7)). CI-W records the token but cannot judge it (P2.1 (7)) | CI, Owner |

**Without the work PC,** gate RS shows that the Rust collector builds, runs and meets the budget on the personal PC. It shows nothing about the work PC, which keeps the Python collector: `collector.implementation` defaults to `python`.

## 6. Toolchain and dependencies

Nothing in this section has been run. Every statement about tools outside the repository is to verify, and RS-O1 is where it is verified.

### 6.1 Installing Rust as a standard user

| Option | Needs | To verify |
| --- | --- | --- |
| rustup with the MSVC target (rustup's default on Windows) | rustup per user; Microsoft's C++ build tools and Windows SDK for the linker; a C compiler if SQLite is compiled from source | Whether rustup installs per user without elevation (plan 8.2 says it does: `docs/PLAN.md:2776`); whether the build tools installer needs elevation, as 8.2 suspects; whether the build tools are already installed on a machine |
| rustup with the GNU target | rustup per user; a linker, which rustup may supply; a separate MinGW-w64 C compiler, perhaps unpacked per user, if SQLite is compiled from source | Whether it links with nothing else installed; whether a MinGW-w64 archive runs without elevation |
| Either target, without compiling C | SQLite through a library already on the machine; Windows ships one (`winsqlite3.dll`) | Whether it is on both PCs, its version, and whether `rusqlite` links to it |

**Network traffic.** Whether rustup or cargo contact anything besides their downloads, for example rustup's check for its own updates, is to verify, along with whether such checks can be turned off.

**Where the binaries come from.**

- **Work PC:** built there, from the repository's source at a commit the lead names (6.2).
- **Personal PC:** built there too, the same way. Its saved run proves the exact procedure that the work PC can only report in words, and the gate measures a binary made the way the work PC's would be.
- **CI:** builds its own copy for the CI tests only. No CI-built binary is copied to either PC (section 9, item 9).

### 6.2 The work PC

**The owner's statement** of 2026-11-28 (`docs/STATUS.md` 7.13, the entry of 2026-11-28 16:34), word for word: "I can tell you from experience that my work p c will run in unsigned binary , but I can only guarantee from one I created myself.  So as long as we can compile it on the work machine , it should be fine". This is the owner's statement, not a measurement. What follows from it:

- **Compiled there.** A Rust collector that runs on the work PC is compiled there by the owner, from the repository's source at a commit the lead names. No binary built by CI or on the personal PC is copied there.
- **A toolchain there becomes a requirement.** If the work PC takes part, a toolchain that installs and builds there as a standard user is a requirement of the Rust phase, and the first thing RS-O1 shows there.
- **Unchanged: nothing leaves the work PC.** Nothing is committed or pushed from it. The binary and every output stay there, and results come by the owner's word (`docs/STATUS.md` 7.10, the owner's answers of 2026-11-28).
- **Unchanged: the stop rules.** Stop rules 4 and 5 apply to the install, the crate fetch, the build and the first run. A request to elevate, or a block, warning or prompt from security software, stops the work at that step. It is never clicked through or worked round (`prompts/02-orchestration-prompt.md:58-59`).
- **Fetching crates.**
  - A build downloads crates from crates.io, and rustup downloads the toolchain (to verify which hosts). That is developer tools fetching code to the machine, not Submeter sending data out, so fixed rule 3 is not touched. The `uv sync` of the owner check run already fetches Python packages there (plan 6.2 step 4).
  - The employer's network may block it (to verify in RS-O1).
  - The alternative is `cargo vendor`: the crates' source is committed to the repository, and builds run with `--offline` from the clone the work PC already pulls. That costs repository size (to verify), a re-vendor on every crate update, and code in the repository that reviewers do not read. An offline toolchain archive that unpacks per user is to verify (decision 10).

**Whether the work PC takes part** in RS-O1 and RS-O2 is the owner's choice, put as options in decision 9. Those options are this proposal's suggestion, not the owner's words. Both tasks go beyond the work-PC sessions the owner has agreed so far (section 9, item 11).

The owner has also said they may adopt and extend the finished version on the work PC (`docs/STATUS.md` 7.12, the owner's answers of 2026-11-28 10:58).

### 6.3 Crates likely needed

Each crate needs approval (`AGENTS.md:49`). Names and features are to verify in each crate's documentation.

| Need | Likely crate | Note |
| --- | --- | --- |
| Windows API | `windows-sys` or `windows` | NtQuerySystemInformation, PDH, Job Objects, GetProcessTimes, the file lock |
| SQLite | `rusqlite` | The bundled build compiles C; a system library avoids that (6.1) |
| Serialisation | `serde`, `serde_json` | Run files, V10's JSON, fixtures written by Pydantic (`docs/PLAN.md:2554`) |
| Regular expressions | `regex`, or `fancy-regex` if look-around stays | `regex` is believed to support no look-around (to verify); `redact.py:27-29` uses it |
| Linux calls | `libc` or `rustix` | `flock`, clock ticks |
| Portable process reading (option) | `sysinfo` is a candidate | Whether it gives integer start stamps, private bytes, I/O, per-field failures and restricted marks at psutil's cost or less (to verify by its documentation, and by timing it beside probe 2) |

Indirect dependencies are fixed in `Cargo.lock`. A supply-chain check (`cargo-deny`, `cargo-vet`) is an option.

### 6.4 CI, finding the binary, and two systems from one source

- **CI.** RS-W0-T1 adds Rust steps to `ci.yml`'s jobs on `windows-2025` and `ubuntu-24.04` (`docs/PLAN.md:2598`): format, lint, test, and the examples the Python tests run. Whether the runner images carry Rust is to verify; if not, a setup step pinned by commit is added.
- **Finding the binary.** Through a `FileMap` path (`files.py:3-6`, the only place paths are built) and the setting `collector.implementation` (decision 11). Shipping the binary in the wheel, for example with maturin, would make every `uv sync` need Rust (to verify in maturin's documentation). A lookup on `PATH` is fragile. Neither is recommended.
- **Two systems, one source.** `#[cfg(windows)]` and `#[cfg(target_os = "linux")]` modules behind the provider traits. The Rust match for `mypy --platform win32` would be `cargo check --target` for the Windows target on Linux. Whether that works without a cross C compiler is to verify; if not, CI-W remains the proof, as for ctypes code today (`docs/PLAN.md:3339`).
- **The lock.** Which Win32 call `msvcrt.locking` makes, and whether a Rust lock collides with it, is to verify through contract item 12's test.

## 7. Risks

| Id | Risk | Shows early as |
| --- | --- | --- |
| K-R1 | **Redaction and attribution drift between the two languages.** Python's `fnmatch`, `str.lower` and `re` with look-around (`redact.py:27-29`, `rules.py:45-46`, `:83-97`) may have no exact Rust equivalent (to verify) | A case passing in one language only (RS.2); one process in different workloads in `top` and in history; P2.7's canary in Rust-written files only |
| K-R2 | **SQLite from two languages** at different versions (to verify which) | RS.4 failing; `integrity_check` not ok in RS.6; a different checkpoint pattern in the monitor's `-wal` figures |
| K-R3 | **Floating-point sums differ.** Python's `sum()` (`sampler.py:59`) is believed to use compensated summation since 3.12. Rust's `Iterator::sum` is believed to add in order, and `HashMap` to iterate in an unspecified order. All three are to verify in Python 3.12's "What's New" and Rust's standard library documentation. `rules.py:245` adds in snapshot order | RS.3 off by a few ulps on REAL columns; hence RS.3's tolerance, with integers exact |
| K-R4 | **The toolchain does not install or build on the work PC** without elevation, or crates cannot be fetched there | RS-O1's words on the work PC, if it takes part; any elevation prompt, even on the personal PC |
| K-R5 | **The "one language" property is lost** (`docs/11-language.md:9`; the cost the brief names, `:16`) | The owner's review time; review rounds per Rust task against `docs/STATUS.md` 11's figures |
| K-R6 | **Effort is larger than estimated.** P0's script tasks ran to 989 and 1294 lines against size M (PD-001, PD-004 in `docs/STATUS.md` 9) | RS-W3 tasks past about 600 lines at review |
| K-R7 | **Rust does not fix the problem.** It removes interpreter time only (`docs/PLAN.md:2712`) | P0.9's split, and V9's split in case B; see below |
| K-R8 | **No psutil in Rust,** so the fallback and the Linux reader must be written or found (6.3, `sysinfo`) | RS-W3-T1's fallback test; RS-W3-T3's size |
| K-R9 | **Two validators,** if Rust parses the TOML itself | Avoided by V10 |

**Reading probe 2's figures** (K-R7). Let c = u + k be the tick's CPU at 300 processes with the bulk provider (user plus kernel time). The idle limit binds at 50 ms per tick (`docs/PLAN.md:2711`).

- **Rust is worth considering** if c is over 50 ms and k is well under it.
- **It is not worth it for the budget** if k alone reaches 50 ms (`:2770`), or if c is under 50 ms with room left for the server and holders (K4, `:2788`). It may still pay for memory, or for later deep tracing (`docs/11-language.md:25`).
- **The gain is unknown here.** The Linux figure bounds it at the 20 of 36 ms per tick that was Python work after the snapshot (`docs/11-language.md:9`).
- **Memory.** How much of the Python collector's 35 MB of unique memory [Linux] (`docs/PLAN.md:2742`) is the interpreter and libraries, rather than Submeter's own data, is to verify. One way: compare the private bytes of a Python process that only imports psutil and pydantic with the collector's, on the personal PC. RS-O1 records the Rust probe's private bytes.
- **Measuring** the gain rather than bounding it needs the spike of decision 16.

## 8. Decisions for the owner

Each is a recommendation with its cost; none is made. Sizes are plan 3.1's.

1. **Plan on case C, and handle cases A and B by plan 8.2 with sections 5.2 and 5.3.** Recommended. Costs nothing now.
2. **Conformance cases as data in version 1 (V3).** Recommended. Cost: one M task, test-only, in P3-W6's spare place; no extra wave.
3. **Golden raw rows at entry to the Rust phase (RS-W1-T2), not in version 1 (V4).** Recommended.
   - The version 1 option costs plan changes to P2-W4-T3 (M, likely L) and P2-W6-T4 (S), plus upkeep: each later task that changes the rows must regenerate them. P3-W1-T4 owns `store/raw.py` (`docs/PLAN.md:920`), and P5-W2-T2 fills the GPU columns.
   - In `tests/fixtures/recorded/` (P2-O1's folder, `:865`), each regeneration is a change request and an S migration task (plan 7.3.3). In a builder-owned folder, it is one more path on each such task's Owns line.
4. **Write the contract down in version 1 (V5, V6 (b) to (d), V7).** Recommended. Cost: wording in the cards of P2-W1-T1, P2-W3-T1 and P2-W5-T1. V5 is folded into P2-W3-T1 (at risk of passing L), or made an S task in an extra P2 wave after P2-W6, one of the two stop rule 9 allows. It adds text the brief does not have (section 9, items 3 and 5).
5. **The path-list test (V1).** Recommended. Cost: about 30 lines in P2-W5-T1.
6. **User and kernel CPU apart in the soak monitor (V9).** Recommended, because it lets the second decision point (case B) and decision 12 be judged. Cost: wording in P2-W5-T4 and one CSV column.
7. **One regular-expression dialect for `redact_patterns` and rule `cmdline` (V8).** This is a brief change at `docs/08-configuration.md:102` and `:207`. Recommended now, so that no pattern a user writes under version 1 is refused later. Cost: an S task in a P4-W4 spare place. The alternative is `fancy-regex` in Rust later (to verify).
8. **Settings and rules to the collector as JSON on a pipe (V10).** Recommended. Cost:
   - an S task in the other P4-W4 spare place, adding a new `rules show --json`;
   - a short Python start before each collector start;
   - two departures from the brief (section 9, item 10).
9. **When the toolchain is approved, when RS-W0-T1 and RS-O1 run, and whether the work PC takes part.**
   - **Timing.** Recommended: approve the toolchain and run RS-W0-T1 and RS-O1 at entry to the Rust phase. In case A they run in P1 (5.2). Cost then: one L task, about 1 hour on each machine that takes part, and the approvals. Running them during version 1 in case C costs:
     - the approvals now;
     - RS-W0-T1 in a version 1 spare place, P5-W4 if decisions 7 and 8 take P4-W4's two;
     - decision 14 brought forward, with its approval and a new lead session (`docs/PLAN.md:3322`), because `ci.yml` and a Rust crate would then put `AGENTS.md`'s checks list (`:25-33`) and "three at runtime" (`:49`) out of date during version 1;
     - and, if the work PC takes part, the risk that a block or elevation prompt there stops the whole version 1 build (stop rules 4 and 5).
   - **The work PC.** These options are the proposal's suggestion, not the owner's words. Each one that includes the work PC needs the owner's explicit yes, because it goes beyond "Short checks only" (section 9, item 11).
     - (a) Personal PC only. Gate RS then shows nothing about the work PC, which keeps the Python collector.
     - (b) The work PC in RS-O1 only. That shows whether a standard user there can install, fetch, build and run, but not the budget there. About 1 more hour.
     - (c) The work PC in RS-O1 and RS-O2. That adds the work PC's trigger word to RS.5. About 3 more hours.
10. **How crates reach the work PC:** fetched online in RS-O1, with vendoring only if the network blocks the fetch. Recommended. Vendoring costs repository size (to verify), a re-vendor on every update, and unreviewed code in the repository. An offline toolchain is to verify.
11. **Find the binary by a `FileMap` path and a new setting, `collector.implementation`** (a `docs/08` change; section 9, item 4). Recommended. Cost: RS-W5-T2 (M).
12. **The holder stays Python** until a soak, with V9's split, shows holders taking a material share. Recommended. No cost now.
13. **Keep the Python collector for one version after gate RS,** as the fallback when the bulk call fails. Recommended. Cost: two collectors maintained, guarded by RS.2 and RS.3. Keeping it as the Linux collector instead breaks `AGENTS.md:3` (section 9, item 7) and is not recommended.
14. **Reword `AGENTS.md`:** "three at runtime" (`:49`), the checks list (`:25-33`) and the layers rule (`:39`), with `tests/test_fixed_rules.py`'s dependency check. Recommended when the first Rust code is merged: at entry to the Rust phase in cases B and C, at gate P0 in case A. Cost: an approval and a new lead session.
15. **Keep C1.** Recommended. Overturning it would make `top` need a running collector, and would change case A's count (5.2).
16. **A timing spike:** a Rust parse of the bulk snapshot and the deltas, timed beside probe 2 on the personal PC. Recommended only in case A or B, or at entry to the Rust phase. Cost: one S task, about 20 minutes of the owner's time, and the toolchain approved first (decision 9).

**Estimate of effort.** This is an estimate, not a measurement. It counts sessions as plan 10.1 does: one builder session per task, and one or two code reviews per task, one per round (`docs/PLAN.md:3311-3316`).

Case C, counted from the tables of 5.4:

| Wave | Tasks | M | L |
| --- | ---: | ---: | ---: |
| RS-W0 | 1 | 0 | 1 |
| RS-W1 | 3 | 2 | 1 |
| RS-W2 | 4 | 1 | 3 |
| RS-W3 | 4 | 1 | 3 |
| RS-W4 | 4 | 1 | 3 |
| RS-W5 | 4 | 4 | 0 |
| RS-W6 | 2 | 2 | 0 |
| **Total** | **22** | **11** | **11** |

- **Agent runs:** 22 builder sessions, 22 to 44 code reviews, 7 record reviews (one per wave), 1 gate review and at least 1 plan review. That is 22 + 22 + 7 + 1 + 1 = 53 at the least, and 22 + 44 + 7 + 1 + 1 = 75 at the most. Add 1 builder session and 1 or 2 reviews for the spike (decision 16).
- **What this does not count.** A task that runs past L is split or kept whole under plan 3.1, as PD-001, PD-004 and PD-005 were (K-R6).
- **Elapsed time:** wave P0-W2 took from 09:21 to 15:26 on 2026-11-28, about 6 hours (`docs/STATUS.md` 11). Seven waves at about 6 hours each is about 42 hours of build time.
- **Owner time:** RS-O1 about 1 h, RS-O2 about 2 h and RS-O3 about 30 min on the personal PC, so 1 + 2 + 0.5 = 3.5 h. Add 24 h elapsed for the soak and 2 h for the side-by-side run. With the work PC in RS-O1 that becomes about 4.5 h, and with it in RS-O1 and RS-O2 about 6.5 h (decision 9).

**Case B.** 18 tasks (9 M, 9 L) in 7 waves: 18 + 18 + 7 + 1 + 1 = 45 to 18 + 36 + 7 + 1 + 1 = 63 agent runs. Then 3 Rust tasks in P3 and P5 (3 builder sessions and 3 to 6 reviews), with one extra wave in each of P3 and P5 (5.3).

**Case A.** P2 grows from 23 to 28 to 33 tasks, and from 6 waves to at least 7 to 9 (5.2). RS-W0-T1 (L) goes in P1-W3. One or two plan sessions and a plan review come before the replanned P2.

## 9. Where this differs from the brief, the plan and the rulings

None of these is settled here (`AGENTS.md:52-54`).

1. **"Share nothing but the database schema … nothing else changes"** (`docs/11-language.md:11`). Section 2.3 finds more crossing: settings, rules, run files, the pid and lock files, control files, logs, the event format, and the meaning of redaction and the rules.
2. **"Three at runtime"** (`AGENTS.md:49`, checked by `tests/test_fixed_rules.py`), the checks list (`AGENTS.md:25-33`) and "one typed language" (`docs/11-language.md:9`) change once Rust code exists (decision 14).
3. **V5 reverses `docs/06-storage.md:45`:** the raw DDL would be specified in `docs/06`, and `raw.py` would follow it (decision 4).
4. **A new setting,** `collector.implementation`, in `docs/08` (decision 11).
5. **New interface text.** V7 sets collector exit codes, which no brief file gives (decision 4).
6. **I12's assumption** that Linux runs the psutil provider in version 1 (`docs/review/02-rulings.md:156`). In case C a Rust Linux reader comes after version 1, as R151 allows ("Linux polled", `:132`; component 05 after version 1, `docs/PLAN.md:248`). In cases A and B a Rust collector on Linux departs from I12's assumption whatever reader it uses, and that goes to the owner.
7. **Rust on Windows with Python on Linux,** an option in 5.2 item 3 and decision 13, conflicts with "Linux must work from the same code" (`AGENTS.md:3`), "Linux runs polled from the same codebase" (`docs/01-overview.md:25`) and "Linux must work from the same codebase" (`docs/17-build-prompt.md:21`).
8. **The regular-expression dialect** of `redact_patterns` and rule `cmdline` is unstated (`docs/08-configuration.md:102`, `:207`). The code uses Python's, look-around included (decision 7).
9. **The binary for the work PC.** Plan 8.2 suggests a binary "built on the Windows runner" (`docs/PLAN.md:2776`). The owner's statement (6.2) points the other way for the work PC: compile it there.
10. **V10's pipe and child processes, and a new command.**
    - The collector would start CLI commands and read their output through a pipe, where the brief says "Three programs share nothing but files on disk" (`docs/17-build-prompt.md:53`; `docs/05-data-flow.md:5`) and "Files are the only channel to the running programs" (`docs/17-build-prompt.md:61`).
    - V10 adds `submeter rules show --json`, where the brief names only `rules test` (`docs/13-build-list.md:70`; `docs/17-build-prompt.md:253`).
    - It adds the hand-over of the `submeter` path from `daemon start` and `install` (decision 8).
11. **More work-PC sessions.** RS-O1 (a toolchain install and a build) and RS-O2 (probe runs and a build) on the work PC go beyond plan 3.1's list: "the owner runs P0-O1 and P0-O2 there and, from P1 on, only the owner check run" (`docs/PLAN.md:230`). They also go beyond the owner's answer "Short checks only" (`docs/STATUS.md` 7.12, the owner's answers of 2026-11-28 10:58). Including the work PC needs the owner's explicit yes (decision 9).
12. **The psutil fallback** (`docs/13-build-list.md:14`) cannot exist in Rust as written (decision 13).
13. **Side by side.** RS-O3 runs two collectors at once. One writer per file holds only through separate `SUBMETER_HOME` folders, and the run cannot judge the budget, which sums every Submeter process (`docs/17-build-prompt.md:299`).
14. **A Rust extension inside the Python collector** (PyO3 with maturin) is not among the brief's options (`docs/11-language.md:13-19`). It would keep the interpreter's memory, and it may make every `uv sync` need Rust (to verify in maturin's documentation whether installing from source always compiles the Rust part). It is not proposed; it is named so that the owner knows it was considered.
15. **CI labels.** The lead asked for `windows-latest` and `ubuntu-latest`. The plan and `ci.yml` pin `windows-2025` and `ubuntu-24.04` (`docs/PLAN.md:2598`), and this proposal follows them.
