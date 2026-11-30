# Proposal: moving the Submeter collector from Python to Rust

**In short.**

- **What is proposed.** Rewrite one program in Rust: the collector, which reads every process on every tick and writes the raw files. The launcher, the server, the command line and the report stay in Python.
- **When.** By default after version 1 ships in Python, as a phase of its own, "RS". It comes sooner only if probe 2 shows at gate P0 that the Python collector is too expensive and the owner then chooses Rust (decision B2).
- **On the work PC,** the Rust collector would be compiled on that machine itself, by the owner, from the repository's source. That follows the owner's statement in section 6.2.
- **What it would cost.** An estimated 19 builder tasks in 6 waves: 19 to 32 builder sessions, and about 46 to 65 agent runs with reviews. It would also take about 5 hours of the owner's attended time and one 24-hour soak (section 8, "Estimate").
- **What the owner is asked.** The 16 decisions of section 8. Six of them are low-cost changes that version 1 could make now to keep the later rewrite small. The rest can wait until the Rust phase starts.
- **Nothing in version 1 changes unless the owner decides so.**

**Status.** A proposal for the owner to review. Round 1 was written on 2026-11-28, and this revision of 2026-11-30 answers plan review 005 (`docs/tasks/plan-review-005.md`) and the owner's statement on the work PC.

- It decides nothing.
- It changes no ruling, no gate number, no decision of `docs/PLAN.md` 5.6 and no choice of 5.7. Decision B2 stays the owner's, taken on probe 2's output at gate P0 (`docs/PLAN.md:1975`, `:2762-2779`).
- Line references are to `main` at `e53f7a6`. The plan, the brief and the source cited are unchanged there since `90f699f`.

## 1. Scope and sources

**Covered.** Replacing the collector process (component 07, with the providers it runs) by a Rust binary, under two timings:

- (a) probe 2's trigger fires at gate P0, the owner chooses Rust, and P2 is planned again;
- (b) the trigger does not fire, version 1 ships in Python, and the Rust collector comes in a later version.

The owner's view, as the lead reported it: "I think the Rust option will be essential later, but python should suffice for current needs to build evidence for my new laptop request business case."

**Not decided here:**

- B2, or any other decision of plan 5.6.
- C1 or any other choice of 5.7.
- Any gate number.
- R151's decision, "Windows only, with Linux polled and covered by CI" (`docs/review/02-rulings.md:132`), and I12's assumption that Linux runs the psutil provider in version 1 (`docs/review/02-rulings.md:156`).
- The three fixed rules (`AGENTS.md:9-11`).
- Any dependency.

**Sources.**

- `docs/11-language.md` in full.
- `docs/PLAN.md`: 8.2 (`:2699-2779`), P0-W6-T2 (`:461-469`), P0.9 and P0.12 (`:2179`, `:2182`), B2 (`:1975`), 10.3 item 2 (`:3436`), 3.6 (`:610`).
- The brief's files on data flow, storage, phases and known limits (`docs/05`, `docs/06`, `docs/15`, `docs/10`), and `docs/reference/windows-priorities.md`.
- The relevant entries of `docs/14-baseline-modules.md`.
- `docs/STATUS.md` 7.10, 7.12, 7.13 and 11.

## 2. What moves to Rust and what stays in Python

The brief already draws the line: "only the collector is rewritten in Rust and nothing else changes" (`docs/11-language.md:11`). It is also the owner's reason for three separate programs: "I want to be able to replace it with a Rust binary later without touching anything else" (`docs/17-build-prompt.md:63`).

### 2.1 Process by process

| Process | Proposal | Reason |
| --- | --- | --- |
| Collector (P2-W5-T1) | Moves to Rust | The hot path, and the only process the trigger judges (`docs/11-language.md:23-24`) |
| Launcher (`submeter run`, P1) | Stays Python | It runs once per tagged run. B2 is decided at gate P0, before P1 starts, and P1 is built as planned whatever B2 says: "P1 does not depend on it … a Rust outcome stops P2 only" (`docs/PLAN.md:2764`) |
| Launcher's detached holder | Stays Python in the first step (decision 12) | It waits until its group is empty. Its CPU counts in the overhead budget, which every soak sums over all Submeter processes (P2.1 (2), `docs/PLAN.md:2238`). Its memory does not count, because the 150 MB covers the collector and the server only (`docs/17-build-prompt.md:299`). Only P2.1 (6) requires a holder to be among the processes measured (`--expect-holder`). No figure for a holder exists yet |
| Server (P3) | Stays Python | Analysis, history and report, where Rust gains little (`docs/11-language.md:17`) |
| CLI, `top`, `rules test`, report | Stay Python | Not on the hot path. `top` takes its own snapshots (C1, `docs/PLAN.md:2001`), so it keeps Python providers whatever the collector is written in |

### 2.2 Module by module

| Module (`docs/14-baseline-modules.md`) | Under the proposal |
| --- | --- |
| `providers.base` (`docs/14:235-248`) | Mirrored as a Rust trait (RS-W1-T3). The Python protocol stays for `top`, `doctor` and the fixture recorder |
| `providers.psutil_provider` (`docs/14:250-273`) | Stays Python for `top` and the recorder. The Rust collector needs a Windows fallback for a failed bulk call and a Linux process reader of its own. Whether a Rust crate could do psutil's job is to verify (K-R8) |
| Windows bulk, system counters, command lines, Job Object reads, GPU (P2-W2-T1, P2-W2-T3, P2-W3-T4, P3-W1-T3, P5-W1-T2, P5-W1-T3) | Rewritten for the collector. Kept in Python too where `top` or `doctor` needs them, as plan 8.2 says (`docs/PLAN.md:2779`) |
| `collector.sampler`, `cadence`, `guard` (`docs/14:275-295`) | Rewritten. Not kept in Python once the Python collector is retired (decision 13) |
| `attribution.rules`, `reconcile` (`docs/14:297-320`) | Rewritten for the collector. Python keeps the matcher for `rules test` (P3-W3-T4) and `top`, so there are two implementations (`docs/PLAN.md:2777`) |
| `privacy.redact` (`docs/14:216-233`) | Rewritten for the collector. Python keeps it for `rules test` and for the other programs' logs |
| `store.raw` (`docs/14:345-369`) | The writer is rewritten. Every reader stays Python: the server, `why`, the report and the soak checker (`docs/05-data-flow.md:46-47`) |
| `store.files`, `control`, `logs`, `runs` | The collector's part is rewritten in Rust: its paths, its lock and pid file, its stop file, its logs, its 7-day cap, and reading live run files |
| `core.config` | Not rewritten, if the collector takes validated settings from Python (decision 8) |

### 2.3 What crosses the boundary

The brief says collector and server "share nothing but the database schema" (`docs/11-language.md:11`). More than the schema crosses, and each item below is a contract (section 3).

- **Out:**
  - the raw day files with `-wal` and `-shm`, and the `event` rows inside them (`docs/06-storage.md:13`, `:57`);
  - the collector's logs (`:18`);
  - its lock file and `NAME.pid` (`:19`; `src/submeter/store/files.py:244-297`);
  - removing `control/stop-collector` on a clean exit (`:53`);
  - the tick log under `SUBMETER_TICK_LOG` (`docs/PLAN.md:781`);
  - its exit codes.
- **In:**
  - `submeter.toml` and `rules.toml`, read at start only;
  - live run files, which hold the holders' pids and start stamps (`docs/06-storage.md:16`);
  - the server's pid file. Together with the holder pids, these give `self_pids`: "`self_pids` from the pid files and the holder pids in live run files" (`docs/PLAN.md:781`). Holders have no pid files of their own;
  - `control/stop-collector`;
  - the environment variables `SUBMETER_HOME` and `SUBMETER_TICK_LOG`;
  - the Job Objects named in run files (P3-W2-T4).
- **Shared meaning, not files:** redaction and the attribution rules. `top` and `rules test` apply them in Python to the same processes that the collector stores.

## 3. The contract a Rust collector must meet

"Pinned by" lists the tests and gate items that fix each item. "Missing" says what a second implementation could not be checked against today. Most existing tests call Python functions, so they pin the code, not the contract.

| # | Item | Specified at | Pinned by | Missing |
| --- | --- | --- | --- | --- |
| 1 | Raw schema and version: eight tables, `schema_version` in `meta`, a same-day second file, readers that accept every version on disk | `docs/06-storage.md:41`, `:125`; `docs/13-build-list.md:37`; `src/submeter/store/raw.py:33-57`; P2-W3-T1 (`docs/PLAN.md:695`) | the five tests of `tests/test_raw.py`; P2-W3-T1's round trips; P2-W5-T4's checker against a `RawFile`-written file (`:812`) | A language-neutral text of the DDL: `docs/06-storage.md:45` makes `raw.py` the source. No test reads a file another writer wrote |
| 2 | Exact sums and change suppression: a row past `cpu_points` (0.5%), past `memory_step` (8 MiB) or after 60 s held; a flush before each UTC hour, at exit and at close; a keyframe at open and every 600 s; a gap batch written in full | `raw.py:1-8`, `:151-172`, `:297-345`; `docs/14:353-356` | `test_raw_file_keeps_sums_exact_and_secrets_out`; `test_a_quiet_process_gets_a_row_each_minute_and_none_crosses_an_hour`; P0-W6-T1 (`docs/PLAN.md:456`); P2.2 | The rows themselves. Sums can be exact while rows differ, which changes P2.8's bytes per tick and the leak check's input |
| 3 | `ProcessKey`: pid plus an integer start stamp (FILETIME; Linux ticks with `boot_id`) | `AGENTS.md:41`; P0-W4-T1 (`docs/PLAN.md:409-410`); K20 (`:2809`) | P0-W4-T1's CreateTime test on CI-W; P2-W2-T1's equal keys (`:653`); `test_sampler_deltas_new_processes_and_pid_reuse` | A test that Rust's key equals Python's for one live process (RS-W3-T1, RS-W3-T3) |
| 4 | Cumulative counters, deltas only in the sampler | `AGENTS.md:42`; `docs/05-data-flow.md:27-29`, `:43` | P2-W3-T3: the same counters at 2 s and 5 s give equal totals (`docs/PLAN.md:716`) | Rust unit tests, and the replay of item 2 |
| 5 | Gap rule and awake seconds | `docs/05-data-flow.md:43`; P2-W1-T2 (`docs/PLAN.md:629`) | the gap tests of `tests/test_sampler.py`; P2.6 (5) and (6) | Cases as data (decision 2) |
| 6 | Redaction before storage: `exe_only` by default, `scrub`, `redact_patterns` | `AGENTS.md:43`; `docs/05-data-flow.md:44`; `docs/08-configuration.md:102`; `src/submeter/privacy/redact.py` | the five tests of `tests/test_privacy.py`; P2-W4-T1's log test; P2.7, the canary scan of every file's bytes (`docs/PLAN.md:2244`) | Cases as data. The dialect of the user's patterns (`docs/08:102` names none; `redact.py:27-29` uses look-around). P2.7 reads bytes and carries over |
| 7 | Unavailable, never zero | `AGENTS.md:47`; `docs/06-storage.md:123-125` | `test_a_group_polling_never_saw_reports_its_io_and_memory_unavailable`; `test_windows_threads_are_unavailable`; P2-W3-T1's None round trips | Golden rows (item 2) would show a 0 written for a NULL |
| 8 | Attribution order, glob matching on lower-cased names, older-parent links, seeding | `docs/05-data-flow.md:44`; `docs/08-configuration.md:207`; `docs/14:305-313`; `src/submeter/attribution/rules.py:83-97` | the nine tests of `tests/test_attribution.py`; P2-W2-T4, P3-W2-T4, P3-W3-T4 | Cases as data. The glob and case rules come from Python's `fnmatch` and `str.lower`. A rule's `cmdline` is a user-written regular expression in Python's dialect (`rules.py:45-46`, `:76`, `:93`), and `docs/08:207` names no dialect |
| 9 | Reconciliation: six terms within 2%; not seen by polling at least −2% | P2-W2-T4 (`docs/PLAN.md:682`) | P2.3, P2.4; P2-W6-T4's replay (`:854`) | Nothing. A Rust pipeline can replay the fixtures (RS-W5-T2) |
| 10 | Guard and cadence | `docs/08-configuration.md:56-70`; P2-W3-T2 (`docs/PLAN.md:705`) | P2-W3-T2's injected-cost test; P2.1 and P2.6, which measure from outside | Rust unit tests of the same cases |
| 11 | One writer per file; the collector writes only its own files | `AGENTS.md:46`; `docs/06-storage.md:9-19` | P2-W5-T1's loop test; P2.7 | A test of every path the collector created against an allowed set (decision 5) |
| 12 | Lock and pid file: one byte at offset 0 (`msvcrt.locking` / `fcntl.flock`); `NAME.pid` holds the pid and the integer stamp | `files.py:196-220`, `:255-256`; `docs/reference/windows-priorities.md:33-44`; P0-W4-T1 (`docs/PLAN.md:410`) | the four lock tests of `tests/test_files.py` | A cross-language test: Python's `holder()` names the Rust collector. Which Win32 call collides with `msvcrt.locking` is to verify |
| 13 | Settings read at start; refused, never clamped; exit 2 for a bad file | `AGENTS.md:45`; `docs/08-configuration.md:116`; P0-W4-T2 | `tests/test_config.py` | The collector's exit codes: no document gives them. And whether Rust validates settings itself or takes them from Python (decision 8) |
| 14 | Event rows with structured fields; start-event digests of settings and rules | `docs/06-storage.md:57`, `:129`; P2-W1-T1 (`docs/PLAN.md:619`) | P2-W1-T1's and P2-W5-T1's tests | The bytes of `event.detail`, and what each digest covers. If either follows Pydantic's output, each switch of collector starts a false epoch |
| 15 | Undecodable text stored escaped, never failing the write | `docs/14:361`; `raw.py:60-62` | `test_undecodable_text_and_a_failed_write_do_not_stop_later_writes` | The rule in byte terms. Today it is Python's `backslashreplace` of a lone surrogate |
| 16 | Crash safety and the kill test's tick log | `docs/06-storage.md:39-40`; `raw.py:84-88`; P2-W5-T1 | P2-W6-T1 and P2.5, which drive the program from outside | `tests/test_kill.py` pointed at the binary (RS-W5-T3) |
| 17 | The three fixed rules | `AGENTS.md:9-11` | `tests/test_fixed_rules.py` (`docs/PLAN.md:397`); P1.12's grep; 0 sockets in every soak (P2.1 (5), P2.6 (7)); no elevated token, judged in the owner's soaks only (P2.6 (7)), because on CI-W it "is recorded but not judged" (P2.1 (7), `docs/PLAN.md:2238`) | `test_fixed_rules.py` walks Python's `ast` and reads `pyproject.toml`. It cannot see Rust source, `Cargo.toml` or a manifest embedded in the binary. A Rust check is needed (RS-W0-T1) |

## 4. What version 1 can do now to keep the rewrite contained

Costs are in plan 3.1's sizes (`docs/PLAN.md:228`). P2 has its only spare builder place in P2-W1, and "Any unplanned task in P2 needs a wave of its own" (`docs/PLAN.md:3304`). P3's only spare place is in P3-W6 (`:1100`); P4-W4 has two (`:1268`) and P5-W4 three (`:1426`). An extra wave counts towards stop rule 9: no more than two beyond a phase's plan (`prompts/02-orchestration-prompt.md:63`). Every row is a recommendation for section 8, and none is made.

| # | Measure | In the plan now? | Cost, and where it fits |
| --- | --- | --- | --- |
| V1 | The collector's only outputs are the documented files, checked by a test that lists every path it created | The outputs, yes (`docs/05-data-flow.md:5`; `tests/test_layers.py:64-71`); the test, no | About 30 lines in P2-W5-T1's card and test file. No new task (decision 5) |
| V2 | The collector is started by executable path, never by import | Yes: console script (`docs/PLAN.md:780`), scheduled task (C2), soak monitor by pid file (P2-W5-T4) | None |
| V3 | Conformance cases as data (JSON Lines under `tests/fixtures/conformance/`): redaction, attribution, the gap rule, raw-writer rows | No | One M task, test-only, in P3-W6's spare place. It overlaps none of P3-W6's Owns lines (`docs/PLAN.md:1105`, `:1115`, `:1125`). No extra wave (decision 2) |
| V4 | Golden raw rows: the rows the Python writer gives for each recorded fixture | Partly: `expected.json` holds workload CPU and the six terms (`docs/PLAN.md:758`, `:854`) | Recommended at Rust-phase entry, not in version 1 (RS-W1-T2). The version 1 option and its upkeep are under decision 3 |
| V5 | The raw DDL written into `docs/06-storage.md` as the specification, with a test that `raw.py` matches it | No; the plan does this for the history file only (P3-W1-T1) | Folded into P2-W3-T1 (L already, so a risk of passing L): about 40 lines of doc and a 20-line test. Or an S task in a wave of its own after P2-W6, one of the two extra waves stop rule 9 allows (decision 4) |
| V6 | No Python-only encodings in files: (a) integer stamps; (b) the escape rule in byte terms; (c) `event.detail` as JSON with documented fields; (d) digests over file bytes | (a) yes, P0-W4-T1 (`docs/PLAN.md:409-410`); (b) to (d) no | Wording in the cards of P2-W1-T1 and P2-W3-T1, and a paragraph in `docs/06`. No size change (decision 4) |
| V7 | The collector's interface written down: no arguments, its environment variables, exit codes (proposed: 0 for a clean stop, 2 for refused settings as `docs/08:116`, one code for "already running") | No | Wording and one test in P2-W5-T1, about 30 lines (decision 4) |
| V8 | One regular-expression dialect, the subset both Python's `re` and a Rust engine accept, for `redact_patterns` (`docs/08:102`) and for rule `cmdline` conditions (`docs/08:207`); `_SECRET_NAME` rewritten without look-around | No | A brief change at two lines, and an S task in one of P4-W4's spare places. It owns `redact.py`, `rules.py`, `tests/test_privacy.py`, `tests/test_attribution.py`, `docs/08-configuration.md` and the conformance files it extends. No extra wave (decision 7) |
| V9 | The soak monitor records user and kernel CPU apart | Probe 2 does (P0.9); the monitor records "CPU times" (`docs/PLAN.md:811`) | Wording in P2-W5-T4 and one CSV column. No new task (decision 6) |
| V10 | The collector gets validated settings and rules as JSON on a pipe: it starts `submeter config show --json` (planned, P1-W1-T1, `docs/PLAN.md:504`) and a new `submeter rules show --json` as child processes and reads their standard output | Partly: `config show --json` is planned | An S task in P4-W4's other spare place, owning `src/submeter/cli/rules.py` and `tests/test_cli_rules.py`. A pipe writes no file, so the one-writer rule is untouched (decision 8) |

## 5. The two timings

### 5.1 Timing (a): the trigger fires at gate P0 and the owner chooses Rust

Plan 8.2 already sets the response: the build stops before P2, P1 goes on, and P2 is planned again (`docs/PLAN.md:2764`, `:2774-2779`; a fire on either machine counts, `docs/STATUS.md` 7.12). It does not repeat 8.2's checklist. The points below extend it.

1. **Read P0.9's split first** (section 7, K-R7). If kernel time alone is over 50 ms per tick at 300 processes, Rust cannot bring the collector inside the idle limit, and the brief's other option is longer intervals (`docs/PLAN.md:2769-2770`).
2. **Run RS-O1 (section 5.2) before the replanned P2 is approved,** once the owner has approved the toolchain and crates. If the owner does not run it on the work PC, or it fails there, nothing shows that a Rust collector can be built where the monitor must run (section 6.2).
3. **Linux.** Under I12's assumption, Linux in version 1 runs psutil (`docs/review/02-rulings.md:156`). A Rust collector on Linux departs from that, whichever Rust reader it uses (section 9, item 6). The other way is to keep the Python collector on Linux, which breaks "Linux must work from the same code" (`AGENTS.md:3`; section 9, item 7).
4. **The bulk fallback.** The build list gives the bulk provider a psutil fallback (`docs/13-build-list.md:14`). Rust needs its own fallback, or the Python collector is the fallback (decision 13).
5. **Contract and measures.** Contract items 1, 2, 6, 8 and 12 to 15 become card text, and V3 to V8 become P2 tasks.
6. **Recording fixtures.** The fixture recorder (P2-W4-T3) loads Python classes. To record Rust readings, the binary writes them to standard output and the Python tool anonymises them before anything is written (`AGENTS.md:44`).
7. **The soak monitor** looks for console-script launchers (`docs/PLAN.md:811`). A native binary has none, so the monitor needs a case for it.
8. **Size.** Plan 8.2's rewritten tasks replace Python tasks one for one. Six tasks are added:
   - the crate, CI and probe (RS-W0-T1);
   - the conformance cases (V3);
   - the Rust types, trait and settings intake (RS-W1-T3);
   - the Rust raw writer, because P2-W3-T1 still builds the Python readers;
   - Linux system counters in Rust (RS-W3-T4);
   - finding the binary (RS-W5-T1).

   So P2 goes from 23 to 23 + 6 = 29 tasks. That is one fewer if C1 is overturned (no Python bulk provider for `top`), one fewer if Linux keeps the Python collector (no Rust Linux counters), and one more with the timing spike of decision 16: from 27 to 30 tasks. At the cap of 4 builders a wave (`docs/PLAN.md` 5.4), 29 tasks need at least 8 waves (29 ÷ 4 = 7.25, rounded up), and dependencies may need a ninth, against P2's 6 now. Because P2 is replanned, the new plan sets its own wave count, and stop rule 9 counts from that.

### 5.2 Timing (b): version 1 ships in Python and Rust comes later

**Entry condition.** All of these hold:

- Gate P5 is approved (rows D1 to D18 of plan 1.2).
- The owner has approved the toolchain, the crate list and the way crates reach the work PC (decisions 9 and 10).
- RS-O1 has run on the personal PC and, if the owner chose to run it there, on the work PC. The work PC reported "built and runs", or the owner has ruled on its result.

**Ids, sizes and OS** follow plan 3.1 (`docs/PLAN.md:226-229`). The crate lives in `collector-rs/`, outside the wheel (`pyproject.toml` packages `src/submeter` only) and outside `tests/test_layers.py`. RS-W0-T1 writes `Cargo.toml` with every approved crate, and `src/lib.rs` with a `mod` line and an empty file for every module. Each later task then owns only its own module and test files, so no wave shares `Cargo.toml`, `Cargo.lock` or `lib.rs`. This is not plan choice C8, which registers CLI commands by discovery (`docs/PLAN.md:2008`). It serves the same end: no shared file inside a wave.

**Wave RS-W0 (1 builder)**

| Task | What | Owns | Tests first | Size | OS |
| --- | --- | --- | --- | --- | --- |
| RS-W0-T1 | Crate scaffold with every approved crate and stub module; a probe binary (one bulk snapshot on Windows, one `/proc` read on Linux, printing the count and its own private bytes); the Rust CI job; the Rust fixed-rule check; RS-O1's procedure | `collector-rs/Cargo.toml`, `collector-rs/Cargo.lock`, `collector-rs/rust-toolchain.toml`, `collector-rs/src/`, `collector-rs/tests/fixed_rules.rs`, `.github/workflows/ci.yml`, `tests/test_project.py`, `docs/rust/rs-o1-procedure.md` | `ci.yml` read as text has the Rust job on both runners. The fixed-rule check fails on a planted `TerminateProcess`, `SetPriorityClass`, `std::net`, a network crate, or a manifest asking for `requireAdministrator`, and passes on the scaffold. The probe's output parser is tested on a recorded line | L | either (both runners) |

**RS-O1 · Owner: install, build and run on both machines** (after RS-W0, at a commit the lead names)

- **On each machine, as the standard user, from the procedure of RS-W0-T1:**
  1. Install the approved toolchain (section 6.1).
  2. Fetch the crates, or use the vendored copy (decision 10).
  3. Build the probe from the repository's source at the named commit.
  4. Run it.
- **The personal PC** is the machine of record. Its outputs are saved and pushed on `owner/RS-O1`: each step's output, any elevation prompt, the build time, and the probe's private bytes and count.
- **The work PC** gives one word per step: "installed", "fetched", "built" and "runs", or "failed" at the step where it stopped. The built binary and every output stay on the work PC, and nothing is committed or pushed from it (`docs/STATUS.md` 7.10).
- **Stop rules.** A request to elevate, or a block, warning or prompt from security software at any step, ends the run at that step. It is never clicked through or worked round (stop rules 4 and 5, `prompts/02-orchestration-prompt.md:58-59`), and the owner reports it for a ruling.
- **Time:** about 1 hour on each machine (an estimate).

**Wave RS-W1 (3 builders)**

| Task | What | Owns | Tests first | Size | OS |
| --- | --- | --- | --- | --- | --- |
| RS-W1-T1 | Raw-file comparison tool: table by table, key sets and values (integers exact; REAL under RS.3's rule) | `tests/tools/raw_compare.py`, `tests/test_raw_compare.py` | Two files from one batch sequence compare equal; a changed, missing or added row is reported with table and key; a REAL value 1 ulp off passes and one 1e-6 relative off fails | M | either |
| RS-W1-T2 | Conformance cases (V3), if version 1 did not build them, and golden raw rows (V4) from the version 1 writer, in a builder-owned folder | `tests/fixtures/conformance/`, `tests/fixtures/golden/`, `tests/tools/golden_rows.py`, `tests/test_conformance.py` | Every case and every golden file passes against version 1's Python; a planted wrong expectation fails | M | either |
| RS-W1-T3 | Rust records, the provider trait, and the settings and rules intake from the JSON of V10 | `collector-rs/src/model.rs`, `collector-rs/src/provider.rs`, `collector-rs/src/settings.rs`, `collector-rs/tests/model.rs` | The JSON of `examples/submeter.toml` and `examples/rules.toml` parses; an unknown field is refused, as `Record` does (`AGENTS.md:40`); a fake provider implements the trait | L | either |

**Wave RS-W2 (4 builders).** Each task depends on RS-W1-T3's types and reads RS-W1-T2's cases.

| Task | What | Owns | Tests first | Size | OS |
| --- | --- | --- | --- | --- | --- |
| RS-W2-T1 | Redaction | `collector-rs/src/redact.rs`, `collector-rs/tests/redact.rs` | Every redaction case | M | either |
| RS-W2-T2 | Rules, attribution and `aggregate`, and `reconcile` given deltas | `collector-rs/src/attribution.rs`, `collector-rs/tests/attribution.rs` | Every attribution case; the six terms for deltas given in the cases. The end-to-end check against `expected.json` is RS-W5-T2's, because it needs the sampler | L | either |
| RS-W2-T3 | Raw writer: schema v1, change suppression, keyframes, hour flush, undo on a failed write, escapes, events | `collector-rs/src/raw.rs`, `collector-rs/tests/raw.rs`, `tests/test_rust_raw.py` | Every raw-writer case gives its golden rows (RS-W1-T1); Python's readers and the soak checker read a Rust-written file; `PRAGMA integrity_check` ok | L | either |
| RS-W2-T4 | Sampler, gap rule, awake seconds, anchored stamps, cadence and guard | `collector-rs/src/sampler.rs`, `collector-rs/src/cadence.rs`, `collector-rs/tests/sampler.rs` | The gap cases; P2-W3-T2's injected 95 ms tick; P2-W4-T4's clock-step cases under B8 | L | either |

**Wave RS-W3 (4 builders).** Each implements RS-W1-T3's trait.

| Task | What | Owns | Tests first | Size | OS |
| --- | --- | --- | --- | --- | --- |
| RS-W3-T1 | Windows bulk provider, command lines with limited access, USS, and a per-process fallback | `collector-rs/src/win/bulk.rs`, `collector-rs/src/win/cmdline.rs`, `collector-rs/tests/win_bulk.rs`, `tests/test_rust_keys.py` | P2-W2-T1's synthetic buffer with size and offset checks; on CI-W, Rust's key for the test's own process equals Python's; the access mask is PROCESS_QUERY_LIMITED_INFORMATION | L | Windows (CI-W) |
| RS-W3-T2 | Windows system counters (PDH) and `SystemInfo` | `collector-rs/src/win/system.rs`, `collector-rs/tests/win_system.rs` | P2-W2-T3's cases, with B4's rule | L | Windows (CI-W) |
| RS-W3-T3 | Linux process reader: CPU, memory, I/O, command line, PF_KTHREAD, child time, start ticks, `boot_id` | `collector-rs/src/linux/process.rs`, `collector-rs/tests/linux_process.rs` | P2-W2-T2's Linux cases on fixtures; R40's reaped child; Rust's key equals Python's | L | Linux (CI-L) |
| RS-W3-T4 | Linux system counters: per-core busy and idle from `/proc/stat`, available memory from `/proc/meminfo`, irq and softirq, on-battery, cgroup reads if B5 keeps R60. These fill `system_raw`'s NOT NULL `cpu_busy_s` and `memory_available_bytes` (`raw.py:53-55`) and feed reconciliation | `collector-rs/src/linux/system.rs`, `collector-rs/tests/linux_system.rs` | Fixture readings of both files give the values psutil gives for the same fixture; P2-W4-T2's Linux cases | M | Linux (CI-L) |

**Wave RS-W4 (4 builders)**

| Task | What | Owns | Tests first | Size | OS |
| --- | --- | --- | --- | --- | --- |
| RS-W4-T1 | The collector program: lock and pid file compatible with `holder()`, stop file, logs without command lines, the 7-day cap, events, the tick log, exit codes (V7), and a replay mode that takes fixture JSON Lines in place of providers | `collector-rs/src/main.rs`, `collector-rs/src/program.rs`, `tests/test_rust_collector.py` | P2-W5-T1's loop cases, driven from Python against the binary; `holder()` names it; V1's path list | L | either |
| RS-W4-T2 | Live group reads from Job Objects named in run files (reads only, never SetInformationJobObject) | `collector-rs/src/win/job.rs`, `collector-rs/tests/win_job.rs` | P3-W1-T3's cases | M | Windows (CI-W) |
| RS-W4-T3 | Windows GPU load and adapter VRAM | `collector-rs/src/win/gpu.rs`, `collector-rs/tests/win_gpu.rs` | P5-W1-T2's fixture cases | L | Windows (CI-W) |
| RS-W4-T4 | Linux GPU load | `collector-rs/src/linux/gpu.rs`, `collector-rs/tests/linux_gpu.rs` | P5-W1-T3's fixture cases | L | Linux (CI-L) |

**Wave RS-W5 (3 builders)**

| Task | What | Owns | Tests first | Size | OS |
| --- | --- | --- | --- | --- | --- |
| RS-W5-T1 | Finding and starting the binary: a `FileMap` path, the `collector.implementation` setting, `daemon install` and `start`, a `doctor` row (decision 11) | `src/submeter/store/files.py`, `src/submeter/core/config.py`, `src/submeter/cli/daemon.py`, `src/submeter/cli/doctor.py`, `tests/test_files.py`, `tests/test_config.py`, `tests/test_cli_daemon.py`, `tests/test_cli_doctor.py`, `docs/08-configuration.md` | An unknown value of the setting is refused with the allowed values; `daemon install` registers the binary when "rust" is chosen; `doctor` names the collector that ran | M | either |
| RS-W5-T2 | End-to-end replay and the gate-RS harness, under plan 6.2's harness contract: one `test_rs_<k>_…` per CI item, each writing `RS.<k>.json` | `tests/test_rust_replay.py`, `tests/test_gate_rs.py` | Each recorded fixture of P2-O1 and P5-O1, run through RS-W4-T1's replay mode, gives `expected.json`'s values and the golden rows under RS.3's rule | M | either |
| RS-W5-T3 | The soak, the soak tools and the kill test pointed at the binary: a native process found through its pid file with no launcher, and the schedule run with the Rust collector | `.github/workflows/soak.yml`, `tests/tools/soak_schedule.py`, `tests/test_soak_workflow.py`, `tests/tools/soak/`, `tests/test_soak_tools.py`, `tests/test_kill.py` | The monitor finds a native collector from its pid file; the kill test's 3-trial variant passes against the binary on both runners | M | either |

**Owner tasks after RS-W5**

- **RS-O2 · Measurements and soak.**
  - P0.9's runs with the Rust collector on the personal PC, with the binary built there at the gate commit.
  - P2-O2's 24-hour soak, with one sleep.
  - The work PC builds at the same commit and gives the trigger word.
  - About 2 hours, and 24 hours elapsed.
- **RS-O3 · Side by side.**
  - Both collectors run for 2 hours on the personal PC under P2-W6-T2's load schedule.
  - Each has its own `SUBMETER_HOME`, so each file still has one writer and each lock is separate.
  - Each collector sees the other as an ordinary process, and the overhead doubles while both run, so this run judges agreement, not the budget.
  - About 30 minutes attended.

**Gate RS.** Every number is a plan gate number except RS.3's tolerance and RS.7's agreement bound. Those two are proposed here, and the owner sets them in the end.

| Item | Pass criterion | Where |
| --- | --- | --- |
| RS.1 | `ci.yml` concludes `success` on both runners: the seven Python checks and the Rust job (format, lint, test, fixed-rule check) | CI-W, CI-L |
| RS.2 | Every conformance case passes in both languages: 0 failures, 0 skips | CI-W, CI-L |
| RS.3 | For every fixture of P2-O1 and P5-O1, the Rust replay matches `expected.json` and the golden rows: the same key set in every table, integers equal, and REAL values within 1e-9 × max(1, \|expected\|) (proposed) | CI-W, CI-L |
| RS.4 | Python's raw readers, the server's rollup, `why` and the soak checker read a Rust-written file with the same results as for the Python-written one; `PRAGMA integrity_check` ok | CI-W, CI-L |
| RS.5 | P0.9 repeated: with the bulk provider at 300 processes, at most 60 ms of CPU per tick at 2 s, 50 ms at 5 s, and 83,886,080 private bytes. Reported beside P0-O2's and P2-O2's Python figures, with user and kernel time apart. The work PC gives its word | Owner (RS-O2) |
| RS.6 | P2.1, P2.2, P2.3, P2.5, P2.6 and P2.7 run again unchanged with the Rust collector, through RS-W5-T3's soak and kill test | CI-W, CI-L, Owner |
| RS.7 | Side by side: for each workload over 1 CPU-s in a 10-minute window, the two collectors agree within max(2%, 0.1 CPU-s) (proposed); the P2.2 burners stay within P2.2's bound in both | Owner (RS-O3) |
| RS.8 | Fixed rules: RS.1's fixed-rule check; 0 sockets at every soak sample on all runners and the owner's PC; no elevated token at every sample of the owner's soak (P2.6 (7)). CI-W records the token but cannot judge it (P2.1 (7)) | CI, Owner |

## 6. Toolchain and dependencies

Nothing in this section has been run. Every statement about tools outside the repository is to verify, and RS-O1 is where it is verified.

### 6.1 Installing Rust as a standard user

The owner's statement (6.2) makes this a requirement of the Rust phase: the toolchain must install and build on the work PC with no administrator rights. The alternatives, and what each needs:

| Option | Needs | To verify |
| --- | --- | --- |
| rustup with the MSVC target (`x86_64-pc-windows-msvc`, rustup's default on Windows) | rustup per user, plus Microsoft's C++ build tools and the Windows SDK for the linker; also a C compiler if SQLite is compiled from source | Whether rustup installs per user without elevation (plan 8.2 says it does: `docs/PLAN.md:2776`). Whether the build tools installer needs elevation, which plan 8.2 suspects. Whether the employer has already installed the build tools on the work PC; if so, nothing needs elevation |
| rustup with the GNU target (`x86_64-pc-windows-gnu`) | rustup per user; a linker, which rustup may supply for this target; a separate MinGW-w64 C compiler, possibly unpacked per user, if SQLite is compiled from source | Whether rustup's GNU toolchain links with no other install; whether a MinGW-w64 archive unpacks and runs without elevation |
| Either target, without compiling C | SQLite through a library already on the machine instead of the crate's bundled C source. Windows ships a SQLite library of its own (`winsqlite3.dll`) | Whether that library exists on both PCs, its version, and whether `rusqlite` can link to it. This would remove the need for a C compiler |

**Where the binaries come from.**

- **Work PC:** built there, from the repository's source at a commit the lead names (6.2).
- **Personal PC:** built there too, the same way and at the same commit. The personal PC is the machine of record, so its saved run proves the exact procedure that the work PC can only report in words. The gate measurements (RS.5 to RS.7) are then taken on a binary made the way the work PC's is made.
- **CI:** builds its own copy for the CI tests only. No CI-built binary is copied to either PC. This replaces the idea in plan 8.2 of a binary built on the Windows runner (`docs/PLAN.md:2776`; section 9, item 9).

### 6.2 The work PC

**The owner's statement** of 2026-11-28 (`docs/STATUS.md:401`), word for word: "I can tell you from experience that my work p c will run in unsigned binary , but I can only guarantee from one I created myself.  So as long as we can compile it on the work machine , it should be fine". This is the owner's statement, not a measurement. What follows from it:

- **The binary is compiled on the work PC.** The Rust collector that runs on the work PC is compiled there, by the owner, from the repository's source at a commit the lead names. No binary built by CI or on the personal PC is copied there.
- **Building there becomes a requirement.** A toolchain that installs and builds on the work PC as a standard user is a requirement of the Rust phase, and the first thing RS-O1 must show. If it cannot be met, the Rust collector does not run on the work PC, and the owner decides what follows.
- **Unchanged: nothing leaves the work PC.** Nothing is committed or pushed from it. The built binary and every output stay there, and results come by the owner's word (`docs/STATUS.md:351`).
- **Unchanged: the stop rules.** Stop rules 4 and 5 apply to installing the toolchain, fetching crates, building and the first run. A request to elevate, or a block, warning or prompt from security software, stops the work at that step. It is never clicked through or worked round (`prompts/02-orchestration-prompt.md:58-59`).
- **Fetching crates.**
  - A build downloads the crates from crates.io, and rustup downloads the toolchain from the Rust project's servers (to verify which hosts). That is the developer tools fetching code to the machine, not Submeter sending data out, so fixed rule 3 is not touched. The same kind of traffic already happens when `uv sync` fetches Python packages there in the owner check run (plan 6.2 step 4).
  - The employer's network may still block or inspect it (to verify in RS-O1).
  - The alternative is offline vendoring: `cargo vendor` copies the crates' source into the repository, and the work PC builds with `--offline` from the clone it already pulls. The cost is the vendored folder's size in the repository, a re-vendor on every crate update, and code in the repository that reviewers do not read. Its size is to verify.
  - The toolchain itself would still need fetching, or an offline toolchain archive that unpacks per user (to verify). This is a point for the owner (decision 10).

**When RS-O1 runs.**

- **By default, at entry to the Rust phase, after version 1.** Run during version 1, an elevation request or a security block on the work PC would trigger stop rule 4 or 5 and stop the whole version 1 build until the owner ruled. It would also need the toolchain and crates approved now, and RS-W0-T1 placed in a version 1 wave (decision 9).
- **The work-PC run is the owner's choice.** It happens only if the owner judges that installing a developer toolchain there is acceptable under the employer's policy; otherwise ask the employer's IT first. Without it, gate RS has the personal PC only, and the work PC remains unproven (RS.5's word missing).

The owner has also said they may adopt and extend the finished version on the work PC (`docs/STATUS.md:373`). A toolchain there serves that too.

### 6.3 Crates likely needed

Each crate needs approval (`AGENTS.md:49`). Names and features are to verify in each crate's documentation.

| Need | Likely crate | Note |
| --- | --- | --- |
| Windows API | `windows-sys` or `windows` (Microsoft's bindings) | NtQuerySystemInformation, PDH, Job Objects, GetProcessTimes, the file lock |
| SQLite | `rusqlite` | The bundled build compiles C. A system library avoids that (6.1). Both to verify |
| Serialisation | `serde`, `serde_json` | Run files, the settings JSON of V10, fixtures written by Pydantic (`docs/PLAN.md:2554`) |
| Regular expressions | `regex`, or `fancy-regex` if look-around stays | The `regex` crate is believed to support no look-around or back-references (to verify), and `redact.py:27-29` uses look-around |
| Linux calls | `libc` or `rustix` | `flock`, clock ticks. A hand-written `/proc` reader keeps the list short |
| Portable process reading (option) | `sysinfo` is a candidate | Whether it gives integer start stamps, private bytes, I/O, per-field failures and restricted marks at psutil's cost or less is to verify, by reading its documentation and timing it beside probe 2 |

Indirect dependencies are fixed in `Cargo.lock`. A supply-chain check (`cargo-deny`, `cargo-vet`) is an option, not a requirement.

### 6.4 CI, finding the binary, and two systems from one source

- **CI.** RS-W0-T1 adds a Rust job to `ci.yml` on the runners it pins, `windows-2025` and `ubuntu-24.04` (`docs/PLAN.md:2598`). It runs format, lint, test and a release build for the Python tests that drive the binary. Whether the runner images carry Rust is to verify; if not, a setup step pinned by commit is added. `tests/test_project.py` reads `ci.yml` and changes with it.
- **Finding the binary.** Through a path that `FileMap` names (`files.py:3-6`: the only place paths are built) and a setting `collector.implementation`, `python` or `rust`, default `python` (decision 11). Two other ways are not recommended:
  - shipping the binary inside the wheel, for example with maturin (to verify), which would make every `uv sync` need a Rust toolchain;
  - a lookup on `PATH`, which is fragile and opaque to `doctor`.
- **Two systems, one source.** One crate, with `#[cfg(windows)]` and `#[cfg(target_os = "linux")]` modules behind one provider trait. The Rust match for `mypy --platform win32` would be `cargo check --target …-windows-…` on Linux. Whether that works without a cross C compiler is to verify; if not, CI-W remains the proof, as for today's ctypes code (`docs/PLAN.md:3339`).
- **The lock.** Which Win32 call `msvcrt.locking` makes, and whether a Rust lock on the same byte collides with it, is to verify through contract item 12's cross-language test.

## 7. Risks

| Id | Risk | Shows early as |
| --- | --- | --- |
| K-R1 | **Redaction and attribution drift between the two languages,** because the Python copies stay for `rules test` and `top`. Python's `fnmatch`, `str.lower` and `re` with look-around (`redact.py:27-29`, `rules.py:45-46`, `:83-97`) may have no exact Rust equivalent (to verify) | A case passing in one language only (RS.2); one process in different workloads in `top` and in history; P2.7's canary in Rust-written files only |
| K-R2 | **SQLite from two languages,** at different versions (to verify which); a feature in the writer the reader lacks | RS.4 failing; `PRAGMA integrity_check` not ok in RS.6; a different checkpoint pattern in the monitor's `-wal` figures |
| K-R3 | **Floating-point sums differ.** Both languages use IEEE 754 doubles, but the results depend on the order of operations. Python's `sum()` (`sampler.py:59`) is believed to use compensated summation since 3.12. Rust's `Iterator::sum` is believed to add in order, and Rust's `HashMap` to iterate in an unspecified order. All three are to verify, in Python 3.12's "What's New" and Rust's standard library documentation. `rules.py:245` adds in snapshot order | RS.3 off by a few ulps on REAL columns, which is why RS.3 has a tolerance and integers must match exactly |
| K-R4 | **The toolchain does not install or build on the work PC** without elevation, or crates cannot be fetched there | RS-O1's words: "failed" at install, fetch or build; any elevation prompt, even on the personal PC |
| K-R5 | **The "one language" property is lost** ("one typed language for a coding agent to keep consistent", `docs/11-language.md:9`). Two toolchains is the cost the brief names (`:16`) | The owner's review time; review rounds per Rust task against `docs/STATUS.md` 11's Python figures |
| K-R6 | **Effort is larger than estimated.** P0's script tasks ran to 989 and 1294 lines against size M (PD-001, PD-004) | RS-W3 tasks past about 600 lines at review; a second round on most of RS-W2 |
| K-R7 | **Rust does not fix the problem.** It removes interpreter time only, not kernel time (`docs/PLAN.md:2712`) | P0.9's split; see below |
| K-R8 | **No psutil in Rust,** so the fallback and the Linux reader must be written or found. Whether `sysinfo` or another crate would do is to verify (6.3) | RS-W3-T1's fallback test; RS-W3-T3's size |
| K-R9 | **Two validators,** if Rust parses the TOML itself | Avoided by V10; otherwise a setting accepted by one and refused by the other |

**Reading probe 2's figures** (K-R7). Let c be the tick's CPU at 300 processes with the bulk provider, from P0.9, with c = u + k (user plus kernel time). The idle limit binds at 50 ms per tick (`docs/PLAN.md:2711`).

- **Rust is worth considering** if c is over 50 ms and k is well under it.
- **Rust is not worth it for the budget** if k alone reaches 50 ms (`docs/PLAN.md:2770`), or if c is under 50 ms with room left for the server and holders (K4, `:2788`). It may still pay for memory, or for the deep tracing the brief names as a later reason to switch (`docs/11-language.md:25`).
- **How much of u Rust keeps is unknown.** The Linux figure only bounds the gain: 20 of 36 ms per tick was Python work after the snapshot (`docs/11-language.md:9`).
- **Memory.** The Python collector's 35 MB of unique memory [Linux] (`docs/PLAN.md:2742`) is mostly interpreter and libraries. RS-O1 records the probe's private bytes.
- **Measuring rather than bounding** needs a timing spike (decision 16).

## 8. Decisions for the owner

Each decision is a recommendation, with its cost; none is made. Sizes are plan 3.1's.

1. **Plan on timing (b), and handle timing (a) by plan 8.2 with section 5.1's points.** Recommended. Costs nothing now.
2. **Build conformance cases as data in version 1 (V3).** Recommended. Cost: one M task, test-only, in P3-W6's spare place; no extra wave.
3. **Build golden raw rows at entry to the Rust phase (RS-W1-T2), not in version 1 (V4).** Recommended.
   - The version 1 option costs plan changes to P2-W4-T3 (M, likely L) and P2-W6-T4 (S), and upkeep: each later task that changes the rows must regenerate them. P3-W1-T4 owns `store/raw.py` (`docs/PLAN.md:920`), and P5-W2-T2 fills GPU columns.
   - In `tests/fixtures/recorded/`, the folder of owner task P2-O1 (`:865`), each regeneration is a change request and an S migration task (plan 7.3.3). In a builder-owned `tests/fixtures/golden/`, it is one more path on each such task's Owns line and a reviewed diff.
4. **Write the contract down in version 1 (V5, V6 (b) to (d), V7).** Recommended. Cost: wording in the cards of P2-W1-T1, P2-W3-T1 and P2-W5-T1, with V5 folded into P2-W3-T1 (L, at risk of passing L); or V5 as an S task in an extra P2 wave after P2-W6, one of the two extra waves stop rule 9 allows. It also adds text the brief does not have (section 9, items 3 and 5).
5. **The path-list test (V1).** Recommended. Cost: about 30 lines in P2-W5-T1; no size change.
6. **User and kernel CPU apart in the soak monitor (V9).** Recommended, because it lets the P2 decision point and decision 12 be judged. Cost: wording in P2-W5-T4 and one CSV column.
7. **One regular-expression dialect for `redact_patterns` and rule `cmdline` (V8).** This changes the brief at `docs/08-configuration.md:102` and `:207`. Recommended now, so that no pattern a user writes under version 1 is refused later. Cost: an S task in P4-W4's spare place. The alternative is `fancy-regex` in Rust later: one more crate, with its own differences (to verify).
8. **Settings and rules to the collector as JSON on a pipe (V10).** Recommended. Cost: an S task in P4-W4's other spare place (a new `rules show --json`), and a short Python start before each collector start. No new file and no new writer.
9. **Approve the toolchain and crates, and run RS-W0-T1 and RS-O1, at entry to the Rust phase.** Recommended. Cost then: one L task, about 1 hour on each PC, and the approvals. Running them during version 1 costs:
   - the approvals now;
   - a place for RS-W0-T1 in a version 1 wave with a spare place (P4-W4 or P5-W4);
   - the risk that a block or prompt on the work PC stops the whole version 1 build (stop rules 4 and 5).

   The work-PC run happens only if the owner judges it acceptable under the employer's policy.
10. **How crates reach the work PC: fetched online in RS-O1, with vendoring only if the network blocks the fetch.** Recommended. Vendoring costs repository size (to verify), a re-vendor on every update, and unreviewed code in the repository. An offline toolchain is to verify.
11. **Find the binary by a `FileMap` path and a new setting, `collector.implementation`** (a `docs/08` change; section 9, item 4). Recommended. Cost: RS-W5-T1 (M).
12. **The holder stays Python** until a soak, with V9's split, shows holders taking a material share. Recommended. No cost now.
13. **Keep the Python collector for one version after gate RS,** as the fallback when the bulk call fails. Recommended. Cost: two collectors maintained, guarded by RS.2 and RS.3. Keeping it as the Linux collector instead is a difference from `AGENTS.md:3` (section 9, item 7) and is not recommended.
14. **Reword `AGENTS.md` at entry to the Rust phase:** "three at runtime" (`:49`), the checks list (`:25-33`) and the layers rule (`:39`), with `tests/test_fixed_rules.py`'s dependency check. Recommended then, not now. Cost: an approval, and a new lead session (`docs/PLAN.md:3322`).
15. **Keep C1.** Recommended. Overturning it would make `top` need a running collector.
16. **A timing spike: a Rust parse of the bulk snapshot and the deltas, timed beside probe 2 on the personal PC,** so that Rust's gain is measured rather than bounded. Recommended only if the trigger fires, or at entry to the Rust phase. Cost: an S task, about 20 minutes of the owner's time, and the toolchain approved first (decision 9).

**Estimate of effort** (an estimate, not a measurement). Timing (b), counted from the tables of 5.2:

| Wave | Tasks | S | M | L |
| --- | ---: | ---: | ---: | ---: |
| RS-W0 | 1 | 0 | 0 | 1 |
| RS-W1 | 3 | 0 | 2 | 1 |
| RS-W2 | 4 | 0 | 1 | 3 |
| RS-W3 | 4 | 0 | 1 | 3 |
| RS-W4 | 4 | 0 | 1 | 3 |
| RS-W5 | 3 | 0 | 3 | 0 |
| **Total** | **19** | **0** | **8** | **11** |

- **Builder sessions:** 19, at one per task (`docs/PLAN.md:3311`). That rises by one, an S task, with the spike of decision 16.
- **Code reviews:** 19 to 38, one or two rounds per task.
- **Other reviews:** 6 record reviews (one per wave), 1 gate review, and at least 1 plan review.
- **Agent runs in all:** 19 + 19 + 6 + 1 + 1 = 46 at the least, and 19 + 38 + 6 + 1 + 1 = 65 at the most.
- **Allowing for overruns:** PD-001 and PD-004 ran past their sizes, and Rust is new to this codebase. I would plan for up to 1.7 times the builder sessions: 19 × 1.7 ≈ 32. The factor is a judgement, not a measurement.
- **Elapsed time:** wave P0-W2 took from 09:21 to 15:26, about 6 hours (`docs/STATUS.md` 11). Six waves at about 6 hours each is about 36 hours of build time.
- **Owner time:** RS-O1 about 1 h on each PC, RS-O2 about 2 h, RS-O3 about 30 min: about 4.5 h in all, plus 24 h elapsed for the soak and 2 h for the side-by-side run.

Timing (a): P2 grows from 23 to 27 to 30 tasks, and from 6 to at least 8 waves (5.1 item 8). One or two plan sessions and a plan review come first.

## 9. Where this differs from the brief, the plan and the rulings

None of these is settled here (`AGENTS.md:52-54`).

1. **"Share nothing but the database schema … nothing else changes"** (`docs/11-language.md:11`). Section 2.3 finds more crossing: settings, rules, run files, the pid and lock files, control files, logs, the event format, and the meaning of redaction and the rules.
2. **"Three at runtime"** (`AGENTS.md:49`, checked by `tests/test_fixed_rules.py`), the checks list (`AGENTS.md:25-33`) and "one typed language" (`docs/11-language.md:9`) all change if Rust code exists (decision 14).
3. **V5 reverses `docs/06-storage.md:45`:** the raw DDL would be specified in `docs/06`, and `raw.py` would follow it (decision 4).
4. **A new setting,** `collector.implementation`, in `docs/08` (decision 11).
5. **New interface text.** V7 sets collector exit codes, which no brief file gives (decision 4).
6. **I12's assumption** that Linux runs the psutil provider in version 1 (`docs/review/02-rulings.md:156`). In timing (b) a Rust Linux reader comes after version 1, as R151 allows ("Linux polled", `:132`; component 05 after version 1, `docs/PLAN.md:248`). In timing (a) a Rust collector on Linux departs from I12's assumption whatever reader it uses, and that goes to the owner.
7. **Rust on Windows with Python on Linux,** an option in 5.1 item 3 and decision 13, conflicts with "Linux must work from the same code" (`AGENTS.md:3`), "Linux runs polled from the same codebase" (`docs/01-overview.md:25`) and "Linux must work from the same codebase" (`docs/17-build-prompt.md:21`).
8. **The regular-expression dialect** of `redact_patterns` and of rule `cmdline` is unstated (`docs/08-configuration.md:102`, `:207`). The code uses Python's, look-around included (decision 7).
9. **The binary for the work PC.** Plan 8.2 suggests "a collector binary built on the Windows runner would avoid installing it on the owner's machine" (`docs/PLAN.md:2776`). The owner's statement (6.2) points the other way for the work PC: compile it there, which needs a toolchain there.
10. **The psutil fallback** (`docs/13-build-list.md:14`) cannot exist in Rust as written (decision 13).
11. **Side by side.** RS-O3 runs two collectors at once. One writer per file holds only through separate `SUBMETER_HOME` folders, and the run cannot judge the budget, which sums every Submeter process (`docs/17-build-prompt.md:299`).
12. **A Rust extension inside the Python collector** (PyO3 with maturin) is not among the brief's options (`docs/11-language.md:13-19`). It would keep the interpreter's memory and make every `uv sync` need Rust. It is not proposed, and is named only so that the owner knows it was considered.
13. **CI labels.** The lead asked for `windows-latest` and `ubuntu-latest`; the plan and `ci.yml` pin `windows-2025` and `ubuntu-24.04` (`docs/PLAN.md:2598`), and this proposal follows them.
