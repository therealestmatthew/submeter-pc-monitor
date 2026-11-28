# Proposal: moving the Submeter collector from Python to Rust

Status: a proposal for the owner to review, written 2026-11-28 on the branch `plan/rust-transition` from `main` at `90f699f`. It decides nothing. It changes no ruling, no gate number, no decision of `docs/PLAN.md` 5.6 and no choice of 5.7. Decision B2 stays the owner's, taken on probe 2's output at gate P0 (`docs/PLAN.md:1975`, `:2762-2779`). Every change to version 1 that it suggests (a plan change, a brief change, a new dependency) is listed under section 8, "Decisions for the owner", as a recommendation with its cost, and none of them has been made. Line references are to `main` at `90f699f`. Planned tasks will move some of the source lines cited.

The owner's view, as the lead reported it from its session: "I think the Rust option will be essential later, but python should suffice for current needs to build evidence for my new laptop request business case." So version 1 stays in Python unless probe 2's trigger fires (B2), and the owner expects a Rust collector afterwards in either case. This document plans that move so that it stays a contained rewrite. It also says what version 1 can do now, at little or no cost, to keep it contained.

## 1. Status and scope

**What this covers.** It covers replacing the collector process (component 07 with the providers it runs) by a Rust binary, under two timings:

- (a) the trigger fires at gate P0 and P2 is planned again around Rust;
- (b) the trigger does not fire, version 1 ships in Python, and the Rust collector comes in a later version.

**What it does not decide.**

- B2, or any other decision of plan 5.6.
- C1 (`top` takes its own snapshots) or any other choice of plan 5.7.
- Any gate number of plan section 6.
- R151's decision that Linux is polled through psutil in version 1 (`docs/review/02-rulings.md:132`).
- The three fixed rules (`AGENTS.md:9-11`).
- A dependency. No Rust toolchain or crate is approved by this document.

**Sources.**

- `docs/11-language.md` in full.
- `docs/PLAN.md`: 8.2 (`:2699-2779`), P0-W6-T2 (`:461-469`), gate items P0.9 and P0.12 (`:2179`, `:2182`), B2 (`:1975`), 10.3 item 2 (`:3436`) and 3.6 (`:610`).
- The brief's data flow and storage files (`docs/05`, `docs/06`), the phases file (`docs/15`), the known limits (`docs/10`) and the Windows priorities (`docs/reference/windows-priorities.md`).
- The `docs/14-baseline-modules.md` entries for the modules named below.
- `docs/STATUS.md` 7.8, 7.10, 7.12 and 11.

## 2. What moves to Rust and what stays in Python

The brief already draws the line: "If phase 0 shows Python missing the budget, only the collector is rewritten in Rust and nothing else changes" (`docs/11-language.md:11`). The owner's reason for the three-process design is the same: "I want to be able to replace it with a Rust binary later without touching anything else" (`docs/17-build-prompt.md:63`). The proposal keeps that line. It moves one process.

### 2.1 Process by process

| Process | Proposal | Reason |
| --- | --- | --- |
| Collector (`programs.collector`, P2-W5-T1) | Moves to Rust | It is the hot path, and the only process the trigger judges (`docs/11-language.md:23-24`). It runs every tick, every process, all day |
| Launcher (`submeter run`, `programs.launcher`, P1) | Stays Python | It runs once per tagged run, and its cost is start-up, not ticks. P1 builds it before any decision on Rust (`docs/PLAN.md:2764`) |
| Launcher's detached holder | Stays Python in the first step. Revisit on measured figures (decision 9) | It sleeps until its group is empty. Its CPU counts in the overhead budget; its memory does not, because the 150 MB (157,286,400 bytes) covers the collector and server only (`docs/17-build-prompt.md:299`). No figure for a holder exists yet. P2.1 (6) and P2.6 measure holders in the soak (`docs/PLAN.md:2238`, `:2243`) |
| Server (`programs.server`, P3) | Stays Python | The analysis, rollups, history and report are where Python's strengths lie, and where Rust gains little (`docs/11-language.md:17`) |
| CLI, `top`, `rules test`, report | Stay Python | Not on the hot path. `top` takes its own snapshots (C1, `docs/PLAN.md:2001`), so it keeps Python providers whatever the collector is written in |

### 2.2 Module by module (today's tree, with the tasks that grow each)

| Module (`docs/14-baseline-modules.md`) | Fate under the proposal |
| --- | --- |
| `providers.base` (`docs/14:235-248`) | The protocol is mirrored as a Rust trait. The Python protocol stays for `top`, `doctor` and the fixture recorder |
| `providers.psutil_provider` (`docs/14:250-273`) | Stays in Python as `top`'s reader and the recorder's. Rust has no psutil. The Rust collector needs its own Windows fallback for a failed bulk call (section 7, risk K-R8), and its own Linux reader, which is in effect component 05 (section 9, item 6) |
| `providers.windows.bulk`, `system`, `cmdline`, `job` (live reads), GPU (P2-W2-T1, P2-W2-T3, P2-W3-T4, P3-W1-T3, P5-W1-T2, P5-W1-T3) | Rewritten for the collector. Kept in Python too only where `top` or `doctor` needs them (C1), as plan 8.2 says (`docs/PLAN.md:2779`) |
| `collector.sampler`, `cadence`, `guard` (`docs/14:275-295`; P2-W1-T2, P2-W3-T2, P2-W3-T3, P2-W4-T4) | Rewritten. Not kept in Python once the Python collector is retired (decision 10) |
| `attribution.rules`, `reconcile` (`docs/14:297-320`; P2-W2-T4, P2-W4-T2, P3-W2-T4) | Matching, `aggregate` and `reconcile` are rewritten. The Python matcher stays for `submeter rules test` (P3-W3-T4) and `top`. So there are two implementations, as plan 8.2 says (`docs/PLAN.md:2777`) |
| `privacy.redact` (`docs/14:216-233`) | Rewritten for the collector. Python keeps it for `rules test` and for the logs of the other programs. Two implementations again |
| `store.raw` (`docs/14:345-369`; P2-W3-T1, P3-W1-T4) | Writer side rewritten. The readers stay Python: the server, `why`, the report and the soak checker all read raw files directly (`docs/05-data-flow.md:46-47`) |
| `store.files`, `control`, `logs`, `runs` (read side) | The collector's subset is rewritten in Rust: its paths, the lock and pid file, its stop file, its logs, its own 7-day cap, and reading live run files. Python keeps the full map |
| `core.config` (`docs/14:177`) | Not rewritten if the collector takes its validated settings from Python (section 3, item 13; decision 6) |

### 2.3 What crosses the boundary

The brief says the collector and server "share nothing but the database schema" (`docs/11-language.md:11`). More than the schema crosses, though. Each item below is a contract that the Rust collector must keep byte- or value-compatible:

- **Out:**
  - the raw day files with their `-wal` and `-shm` (`docs/06-storage.md:13`);
  - the `event` rows inside them (`docs/06-storage.md:57`);
  - the collector's logs (`docs/06-storage.md:18`);
  - its lock file and `NAME.pid` (`docs/06-storage.md:19`; `src/submeter/store/files.py:244-297`);
  - removing `control/stop-collector` on a clean exit (`docs/06-storage.md:53`);
  - the tick log when `SUBMETER_TICK_LOG` is set (P2-W5-T1, `docs/PLAN.md:781`);
  - its exit codes, and its process, which the soak monitor finds through the pid file (P2-W5-T4, `docs/PLAN.md:811`).
- **In:**
  - `submeter.toml` and `rules.toml`, read only at start (`docs/PLAN.md:781`);
  - live run files written by the launcher (`docs/06-storage.md:16`, `:56`);
  - the pid files of the server and of holders, for `self_pids` (I45, `docs/PLAN.md:781`);
  - `control/stop-collector`;
  - the environment variables `SUBMETER_HOME` and `SUBMETER_TICK_LOG`;
  - the Job Objects named in run files (P3-W2-T4).
- **Shared meaning, not shared files:** redaction and the attribution rules. `rules test` and `top` apply them in Python to the same processes that the collector stores. A difference shows the user one workload in `top` and another in the history.

## 3. The contract a Rust collector must meet

"Pinned by" names the tests and gate items that already fix each item, or will once their planned task is merged. "Missing" names what does not pin it in a way a second implementation could be checked against. Most of today's tests call Python functions directly, so they pin the Python code and not the contract.

| # | Contract item | Where specified | Pinned by | Missing |
| --- | --- | --- | --- | --- |
| 1 | Raw schema and its version: eight tables, `schema_version` in `meta`, a same-day second file on another version or `boot_id`, readers that accept every version on disk | `docs/06-storage.md:41`, `:125`; `docs/13-build-list.md:37`; `src/submeter/store/raw.py:33-57`; P2-W3-T1 (`docs/PLAN.md:695`) | `tests/test_raw.py` (five tests at `90f699f`); P2-W3-T1's round-trip tests; P2-W5-T4's checker SQL, tested against a `RawFile`-written file (`docs/PLAN.md:812`) | A language-neutral text of the DDL: `docs/06-storage.md:45` says the columns "start from" `raw.py`, so the Python source is the specification. No test reads a raw file written by anything but `RawFile` |
| 2 | Exact sums and change suppression: a process row when CPU passes `cpu_points` (0.5% of the interval), when memory moves by `memory_step` (8 MiB), or after 60 s held; pending CPU flushed before each new UTC hour, at exit and at close; a keyframe at open and every 600 s; a gap batch written in full | `src/submeter/store/raw.py:1-8`, `:151-172`, `:297-345`; `docs/14:353-356` | `test_raw_file_keeps_sums_exact_and_secrets_out`, `test_a_quiet_process_gets_a_row_each_minute_and_none_crosses_an_hour`; P0-W6-T1's tests for the surviving mutants (`docs/PLAN.md:456`); P2.2 for accuracy against the burners | The rows themselves. Tests check sums and some rows, but nothing records which rows a given sequence of batches must produce. A second writer could keep sums exact and still write different rows, which changes P2.8's bytes per tick and the leak check's input |
| 3 | `ProcessKey`: pid plus an integer start stamp (FILETIME on Windows; clock ticks since boot with `boot_id` on Linux) | `AGENTS.md:41`; P0-W4-T1 (`docs/PLAN.md:409-410`); K20 (`:2809`) | P0-W4-T1's exact CreateTime test on CI-W; P2-W2-T1's test that the bulk and psutil keys are equal (`:653`); `test_sampler_deltas_new_processes_and_pid_reuse` | A test that the Rust provider's key equals Python's for the same live process on CI-W |
| 4 | Cumulative counters from providers; deltas only in the sampler | `AGENTS.md:42`; `docs/05-data-flow.md:27-29`, `:43` | P2-W3-T3: the same counters sampled at 2 s and 5 s give equal totals (`docs/PLAN.md:716`) | Inside a binary the boundary is invisible from Python. It needs Rust unit tests, and the golden replay of item 2 |
| 5 | Gap rule and awake seconds: a gap past 3 × expected + 2 s or when the suspend test fires; deltas kept | `docs/05-data-flow.md:43`; P2-W1-T2 (`docs/PLAN.md:629`) | `tests/test_sampler.py` gap tests (rewritten by P2-W1-T2); P2.6 (5) and (6) | Cases as data (decision 2) |
| 6 | Redaction before storage: `exe_only` by default, `scrub` opt-in, the user's `redact_patterns`; nothing un-redacted in `.db`, `-wal`, `-shm` or logs | `AGENTS.md:43`; `docs/05-data-flow.md:44`; `docs/08-configuration.md:102`; `src/submeter/privacy/redact.py` | The five tests of `tests/test_privacy.py`; `test_raw_file_keeps_sums_exact_and_secrets_out`; P2-W4-T1's log test; gate P2.7, the canary scan of every file's bytes in UTF-8 and UTF-16-LE (`docs/PLAN.md:2244`) | (i) Cases as data that both languages run. (ii) The regular-expression dialect: `docs/08-configuration.md:102` says "regular expressions" and names none, and `redact.py:27-29` uses look-behind and look-ahead (section 7, K-R1). P2.7 is language-blind and carries over unchanged |
| 7 | Unavailable, never zero: NULL in the raw file, partial with a missing count | `AGENTS.md:47`; `docs/06-storage.md:123-125`; R42 (P0-W5-T1) | `test_a_group_polling_never_saw_reports_its_io_and_memory_unavailable`; `test_windows_threads_are_unavailable`; P2-W3-T1's None round-trips | Golden rows (item 2) would show a 0 written where Python writes NULL |
| 8 | Attribution order (group, Submeter itself, rules by priority, parent, then Unattributed or Restricted); globs matched on lower-cased names; parent links only to an older parent; seeding at start from the raw file | `docs/05-data-flow.md:44`; `docs/08-configuration.md:207`; `docs/14:305-313`; `src/submeter/attribution/rules.py:83-97` (`fnmatch.fnmatchcase` after `.lower()`) | The nine tests of `tests/test_attribution.py`; P2-W2-T4, P3-W2-T4 and P3-W3-T4's tests | Cases as data. The glob and case rules are set by Python's `fnmatch` and `str.lower`, which the brief does not describe |
| 9 | Reconciliation: the six terms within 2% of capacity; not seen by polling at least −2% | P2-W2-T4 (`docs/PLAN.md:682`); `docs/15-phases-and-decisions.md:41` | Gate P2.3, P2.4; P2-W6-T4's replay against `expected.json` (`docs/PLAN.md:854`) | Nothing: the replay compares values from the recorded fixtures, which a Rust pipeline can be fed (section 5) |
| 10 | Overhead guard and adaptive cadence: guard order, `overhead_limit` 1% idle and 3% active, the private-bytes share of 150 MB | `docs/08-configuration.md:56-70`; P2-W3-T2 (`docs/PLAN.md:705`) | P2-W3-T2's injected-cost test; gates P2.1 and P2.6, which measure from outside and are language-blind | Rust unit tests that repeat P2-W3-T2's cases |
| 11 | One writer per file; the collector writes only raw files, its logs, its lock and pid file, and the tick log | `AGENTS.md:46`; `docs/06-storage.md:9-19`; `docs/05-data-flow.md:49` | P2-W5-T1's loop test (rows written); P2.7 (no canary anywhere) | A test that lists every path the collector created under `SUBMETER_HOME` against an allowed set. Cheap, and useful for Python too |
| 12 | Lock and pid file: one byte at offset 0 locked with `msvcrt.locking` on Windows and `fcntl.flock` on Linux; `NAME.pid` holds the pid and the start stamp | `src/submeter/store/files.py:196-220`, `:255-256`; `docs/reference/windows-priorities.md:33-44`; P0-W4-T1 makes the stamp an integer (`docs/PLAN.md:410`) | `test_file_map_names_expiry_and_lock`, `test_holder_names_only_the_live_holder_of_a_held_lock`, `test_acquire_waits_for_a_lock_freed_late`, `test_the_windows_lock_makes_the_calls_windows_expects` | A cross-language test: Python's `holder()` names the Rust collector while it runs. Which Windows call Rust must make to collide with `msvcrt.locking` is to verify (section 6.4) |
| 13 | Settings: read only at start; a value out of range refused, never clamped; a bad file gives exit code 2 for the CLI | `AGENTS.md:45`; `docs/08-configuration.md:116`; P0-W4-T2 | `tests/test_config.py`; P0-W4-T2's tests | The collector's own exit codes. No document gives them: `docs/08-configuration.md:116` covers commands with `--file` or `--rules`. And whether the collector validates settings itself (a second validator) or takes them from Python (decision 6) |
| 14 | Event rows: structured fields only; start event with the settings digest and rules digest, `SystemInfo` and version; hardware change; guard actions; workload change after exec | `docs/06-storage.md:57`, `:129`; P2-W1-T1 (`docs/PLAN.md:619`); P2-W3-T1 | P2-W1-T1's record tests; P2-W5-T1's start-event test | The bytes of `event.detail` (`raw.py:38` stores it as TEXT), and what the two digests are computed over. If either depends on Pydantic's JSON output, a Rust writer starts a new epoch at every switch between collectors |
| 15 | Text that is not valid UTF-8 is stored escaped and never fails the write | `docs/14:361`; `src/submeter/store/raw.py:60-62` | `test_undecodable_text_and_a_failed_write_do_not_stop_later_writes` | The escape is Python's: `backslashreplace` of a lone surrogate gives `\udce9`. The rule needs writing in byte terms so that Rust can reproduce it |
| 16 | The kill test's tick log, and crash safety: WAL, `synchronous=NORMAL`, `journal_size_limit` 4 MiB | `docs/06-storage.md:39-40`; `raw.py:84-88`; P2-W5-T1 | P2-W6-T1's kill test and gate P2.5, which drive the binary from outside and carry over | Nothing beyond pointing the test at the binary |
| 17 | The three fixed rules | `AGENTS.md:9-11` | `tests/test_fixed_rules.py` (P0-W3-T3, `docs/PLAN.md:397`); P1.12's grep over `src`; 0 sockets and no elevated token in every soak (P2.1 (5), P2.6 (7)) | `test_fixed_rules.py` walks Python's `ast` and reads `pyproject.toml`, so it cannot see Rust source, `Cargo.toml` or an application manifest embedded in the binary. A Rust check is needed (RS-W1-T3) |

## 4. What version 1 can do now to keep the rewrite contained

Each row says whether the current plan already does it (citing the task) or what adding it would cost. The cost is in builder sessions as plan 3.1 defines them (`docs/PLAN.md:228`). Every row marked "not planned" is a recommendation for section 8. None is made.

| # | Measure | In the plan? | Cost to add |
| --- | --- | --- | --- |
| V1 | The collector's only outputs are the documented files | Yes: `docs/05-data-flow.md:5`, `docs/06-storage.md:9-19`, P2-W5-T1. `tests/test_layers.py:64-71` keeps programs from importing one another | Optional: contract item 11's path-list test, about 30 lines in P2-W5-T1's test file. No size change |
| V2 | The collector is started by an executable path, never by importing it | Yes: `submeter-collector` is a console script (P2-W5-T1, `docs/PLAN.md:780`), the scheduled task registers a program (C2, P3-W5-T3), and the soak monitor finds processes by pid file, not by name (P2-W5-T4) | None |
| V3 | Conformance cases as data: redaction, attribution, the gap rule and the raw writer's rows, kept as JSON Lines under `tests/fixtures/conformance/`, which Python tests read now and Rust tests read later | Not planned | One unplanned M task, test-only, owning `tests/fixtures/conformance/` and `tests/test_conformance.py`. It overlaps no planned Owns line. Best placed after P3-W3-T4, which settles `redact.py` and the rules last; a redaction-only part could come after P2-W1-T3 |
| V4 | Golden raw output: the fixture recorder also writes the raw rows that the Python writer gives for the fixture's ticks (`expected-raw.jsonl`), and the replay compares them | Partly: P2-W4-T3 writes `expected.json` (workload CPU and the six terms) and P2-W6-T4 replays it (`docs/PLAN.md:758`, `:854`). Rows are not recorded | Plan change to P2-W4-T3 (M, likely L) and P2-W6-T4 (S). About 100 to 150 lines. Needs P2-O1's recording to include them, at no extra owner time |
| V5 | The raw DDL written into `docs/06-storage.md` as the specification, with a test that `raw.py`'s DDL equals it | Not planned for raw. The plan does it for the history file (P3-W1-T1, `docs/06-storage.md:45`) | Plan change to P2-W3-T1 (already L): about 40 lines of doc and a 20-line test. Or an S task in P2-W4, where no task holds `docs/06` (P2-W3-T1 holds it in W3 and P2-W6-T2 in W6) |
| V6 | No Python-only encodings in the files: (a) integer start stamps in `process`, `process_raw` and the pid file; (b) the escape rule of contract item 15 written in byte terms; (c) `event.detail` as JSON with documented field names; (d) digests over the files' bytes, not over a Python serialisation | (a) Yes: P0-W4-T1 (`docs/PLAN.md:409-410`). (b) to (d): not stated in any card | (b) to (d): wording in the cards of P2-W1-T1 and P2-W3-T1 and a paragraph in `docs/06`, no size change. A plan change |
| V7 | The collector's interface written down: no arguments, the environment variables it reads, and its exit codes (0 for a clean stop; 2 for refused settings, matching `docs/08-configuration.md:116`; one code for "already running") | Not planned. P2-W5-T1 gives the behaviour but no codes | Wording in P2-W5-T1 and one test, about 30 lines. The codes are a proposal for the owner |
| V8 | One regular-expression dialect for `redact_patterns`, the subset that both Python's `re` and a Rust engine accept, with `_SECRET_NAME` rewritten without look-around | Not planned; `docs/08-configuration.md:102` names no dialect | A brief change (`docs/08`) and an S task in P3, after P3-W3-T4. Patterns written by users under version 1 would then stay valid later. Risk: rewriting a secret-matching expression. The conformance cases of V3 guard it |
| V9 | The soak monitor records user and kernel CPU apart, so that the P2 decision point (`docs/PLAN.md:2764`) can tell whether Rust would help | Probe 2 does it (P0.9); the monitor records "CPU times" (`docs/PLAN.md:811`), and the checker judges the sum | Wording in P2-W5-T4 and one CSV column. No size change |
| V10 | Settings reach the collector already validated: `submeter config show --json` (P1-W1-T1, `docs/PLAN.md:504`) prints the resolved settings, and a rules equivalent prints the parsed rules | Partly: `config show --json` is planned. Nothing prints the parsed rules as JSON | An S task after P3-W3-T4. It lets a Rust collector skip a second TOML validator (decision 6) |

The plan already contains several measures that keep the move contained, and they need nothing new:

- the layer test and the rule that no program imports another;
- the harnesses of P2-W6, which drive the collector from outside (`docs/PLAN.md:2778`);
- the canary gate P2.7, which reads bytes, not code;
- the recorded fixtures with `expected.json`;
- integer start stamps.

## 5. The two timings

### 5.1 Timing (a): the trigger fires at gate P0

Plan 8.2 already says what happens. The build stops before P2, P1 goes on, and P2 is planned again (`docs/PLAN.md:2764`, `:2774-2779`; `docs/STATUS.md` 7.12: either machine fires it). Its checklist covers four headings: dependencies, two implementations, what stays and what is rewritten. This proposal does not repeat it. It adds these points to the replanning:

1. **Is Rust the right response?** Read P0.9's split first (section 7, K-R7). If kernel time alone is over 50 ms per tick at 300 processes, Rust cannot bring the collector inside the idle limit. The brief's other option, longer default intervals (`docs/PLAN.md:2769-2770`), is the one left.
2. **Run the toolchain probe RS-O1 (5.2) before the replanned P2 is approved**, on both machines. If the work PC blocks an unsigned binary, that is stop rule 5 (`prompts/02-orchestration-prompt.md`, section 1), and it decides whether a Rust collector can ship to the machine where the monitor must run.
3. **The Linux reader.** A Rust collector has no psutil. Linux then needs a `/proc` reader in Rust: component 05, which R151 and I12 put after version 1 (`docs/PLAN.md:248`). In timing (a) that conflicts with a ruling, and it goes to the owner (section 9, item 6). One way out: keep the Python collector on Linux in version 1 and ship Rust on Windows only. Two collectors would then ship.
4. **The bulk fallback.** P2-W2-T1's fallback is psutil (`docs/13-build-list.md:14`). Rust needs its own per-process fallback, or the fallback is the Python collector (decision 10).
5. **Contract items 1, 2, 6, 8, 12, 13, 14 and 15 of section 3** become card text for the replanned P2. Measures V3 to V8 of section 4 become tasks of P2 itself, not of a later version.
6. **The fixture recorder** (P2-W4-T3) loads Python provider classes. Recording the Rust providers needs a mode in which the binary writes readings to standard output and the Python tool anonymises them before anything reaches disk (`AGENTS.md:44`), so that the anonymiser stays single.
7. **The soak monitor** finds the console-script launcher and redirector of each Python program (P2-W5-T4, `docs/PLAN.md:811`). A native binary has neither, and the monitor's test needs a case for it.
8. **CI and checks.** RS-W1-T3 of 5.2 moves into P2-W1. The seven `AGENTS.md` checks gain Rust commands, which is an `AGENTS.md` change (decision 11).
9. **Size.** P2 has 23 tasks and 1 spare place (`docs/PLAN.md:3304`). The rewritten tasks of plan 8.2's last bullet, plus RS-W1's three tasks, put P2 at about 26 to 30 tasks and 7 or 8 waves. That is an estimate (section 8).

### 5.2 Timing (b): version 1 ships in Python and Rust comes later

**Entry condition.** All four must hold:

- Gate P5 is approved and version 1 is done (rows D1 to D18 of plan 1.2).
- The owner has approved the toolchain and the crate list (decision 7).
- RS-O1 has run on both machines, and the work PC's word is "runs", or the owner has ruled on a block.
- Measures V3 and V4 exist, either built in version 1 or as RS-W1's first tasks.

**Phase RS.** Ids follow plan 3.1's form with the prefix `RS`. Sizes, OS values and "Tests first" mean what plan 3.1 says (`docs/PLAN.md:226-229`).

**Where the code lives.** The crate lives in `collector-rs/` at the repository root. That keeps it out of the Python wheel (`pyproject.toml` packages `src/submeter` only) and out of `tests/test_layers.py`'s walk. The scaffold task creates every module file as a stub, with every `mod` line and every approved dependency. Each later task then owns only its own module and test files, and nobody shares `Cargo.toml`, `Cargo.lock` or `lib.rs` inside a wave. This is the same device as plan choice C8.

**RS-O1 · Owner: toolchain and binary probe** (can run during version 1; changes no code)

- **Personal PC, as the standard user:**
  - Install rustup per user, and record whether any step asked to elevate.
  - Build the probe crate with the GNU target and, if the build tools install without elevation, the MSVC target.
  - Run the probe built on CI-W.
  - Record its private bytes and the process count it reads.
- **Work PC:** the owner downloads the CI-built probe binary and runs it. The word is "runs", "warned" (a SmartScreen or similar prompt) or "blocked". No toolchain is installed there, and nothing is committed or pushed from it (`docs/STATUS.md` 7.10).
- **Time:** about 30 minutes on the personal PC and 10 on the work PC.
- **The probe:** a builder S task, RS-W0-T1, writes it. It owns `collector-rs-probe/` and is Windows (CI-W). It is a small crate that reads one bulk snapshot and prints the count and its own private bytes.

**Wave RS-W1: contract tooling (3 builders)**

| Task | What | Owns | Tests first | Size | OS |
| --- | --- | --- | --- | --- | --- |
| RS-W1-T1 | Raw-file comparison tool: two raw files compared table by table on key sets and values (integers exactly; REAL under the rule of gate item RS.3) | `tests/tools/raw_compare.py`, `tests/test_raw_compare.py` | Two files written by `RawFile` from one batch sequence compare equal; one row changed, missing or added is reported with its table and key; a REAL value 1 ulp off passes and 1e-6 relative fails | M | either |
| RS-W1-T2 | Conformance cases (V3) and golden raw rows (V4), if version 1 did not build them | `tests/fixtures/conformance/`, `tests/test_conformance.py`, `tests/tools/record_fixture.py`, `tests/test_record_fixture.py` | Every case passes against today's Python; a planted wrong expectation fails | M | either |
| RS-W1-T3 | Crate scaffold, Rust CI job and the Rust fixed-rule check | `collector-rs/Cargo.toml`, `collector-rs/Cargo.lock`, `collector-rs/rust-toolchain.toml`, `collector-rs/src/` (stubs), `collector-rs/tests/fixed_rules.rs`, `.github/workflows/ci.yml`, `tests/test_project.py` | `ci.yml` read as text has the Rust job on both runners; the fixed-rule check fails on a planted `TerminateProcess`, `SetPriorityClass`, `std::net` use or network crate, and on an embedded manifest asking for `requireAdministrator`, and passes on the stubs | M | either (both runners) |

**Wave RS-W2: logic in Rust (4 builders).** Every test in this wave reads the conformance cases of RS-W1-T2.

| Task | What | Owns | Tests first | Size | OS |
| --- | --- | --- | --- | --- | --- |
| RS-W2-T1 | Records and settings intake: serde types for the raw rows, run files and `config show --json` (decision 6) | `collector-rs/src/model.rs`, `collector-rs/src/settings.rs`, `collector-rs/tests/settings.rs` | The JSON of `examples/submeter.toml` printed by Python parses; an unknown field is refused, as in `Record` (`AGENTS.md:40`) | M | either |
| RS-W2-T2 | Redaction | `collector-rs/src/redact.rs`, `collector-rs/tests/redact.rs` | Every redaction case; the P2.7 canary strings never survive | M | either |
| RS-W2-T3 | Rules, attribution, `aggregate` and `reconcile` | `collector-rs/src/attribution.rs`, `collector-rs/tests/attribution.rs` | Every attribution case; the six terms of each `expected.json` tick | L | either |
| RS-W2-T4 | Raw writer: schema v1, change suppression, keyframes, the hour flush, undo on a failed write, the escape rule, events | `collector-rs/src/raw.rs`, `collector-rs/tests/raw.rs`, `tests/test_rust_raw.py` | Every raw-writer case gives the golden rows (RS-W1-T1's comparison); Python's readers and the soak checker read a Rust-written file; `PRAGMA integrity_check` ok | L | either |

**Wave RS-W3: sampler and providers (4 builders)**

| Task | What | Owns | Tests first | Size | OS |
| --- | --- | --- | --- | --- | --- |
| RS-W3-T1 | Sampler, gap rule, awake seconds, anchored stamps, cadence and guard | `collector-rs/src/sampler.rs`, `collector-rs/src/cadence.rs`, `collector-rs/tests/sampler.rs` | The gap cases; P2-W3-T2's injected 95 ms tick; P2-W4-T4's clock-step cases under B8 | L | either |
| RS-W3-T2 | Windows bulk provider, command lines with limited access, USS, and a per-process fallback | `collector-rs/src/win/bulk.rs`, `collector-rs/src/win/cmdline.rs`, `collector-rs/tests/win_bulk.rs`, `tests/test_rust_keys.py` | P2-W2-T1's synthetic buffer and size and offset checks; on CI-W, the key of the test's own process equals the Python provider's (contract item 3); the access mask is PROCESS_QUERY_LIMITED_INFORMATION | L | Windows (CI-W) |
| RS-W3-T3 | Windows system counters (PDH) and `SystemInfo` | `collector-rs/src/win/system.rs`, `collector-rs/tests/win_system.rs` | P2-W2-T3's cases, the B4 rule applied | L | Windows (CI-W) |
| RS-W3-T4 | Linux `/proc` reader (component 05 in Rust): CPU, memory, I/O, command line, PF_KTHREAD, child time, start ticks and `boot_id` | `collector-rs/src/linux/procfs.rs`, `collector-rs/tests/linux_procfs.rs` | P2-W2-T2's Linux cases on fixtures; R40's reaped-child case; the key equals the Python provider's | L | Linux (CI-L) |

**Wave RS-W4: the program (4 builders)**

| Task | What | Owns | Tests first | Size | OS |
| --- | --- | --- | --- | --- | --- |
| RS-W4-T1 | The collector program: the lock and pid file compatible with `holder()`, stop file, logs without command lines, the 7-day cap, start and hardware events, the tick log, exit codes (V7) | `collector-rs/src/main.rs`, `collector-rs/src/program.rs`, `tests/test_rust_collector.py` | P2-W5-T1's loop cases driven from Python against the binary; `holder()` names it; contract item 11's path list | L | either |
| RS-W4-T2 | Live group reads from Job Objects named in run files | `collector-rs/src/win/job.rs`, `collector-rs/tests/win_job.rs` | P3-W1-T3's cases; reads only, never SetInformationJobObject (fixed rule 1) | M | Windows (CI-W) |
| RS-W4-T3 | GPU providers on Windows and Linux | `collector-rs/src/gpu.rs`, `collector-rs/tests/gpu.rs` | P5-W1-T2's and P5-W1-T3's fixture cases, and the P5-O1 replays | L | Windows (CI-W), Linux (CI-L) |
| RS-W4-T4 | Finding and starting the binary: a `FileMap` path, the `collector.implementation` setting, `daemon install` and `start`, and a `doctor` row naming the collector and its version (decisions 8 and 10) | `src/submeter/store/files.py`, `src/submeter/core/config.py`, `src/submeter/cli/daemon.py`, `src/submeter/cli/doctor.py`, `tests/test_cli_daemon.py`, `tests/test_files.py`, `tests/test_config.py`, `tests/test_cli_doctor.py`, `docs/08-configuration.md` | An out-of-range value for the setting is refused with its range; `daemon install` registers the binary's path when "rust" is chosen; `doctor` shows which collector ran | M | either |

**Owner tasks after RS-W4**

- **RS-O2 · Rust collector measurements and soak.** P0.9's runs with the Rust collector on the personal PC, then P2-O2's 24-hour soak with one sleep, using the soak tools unchanged. The work PC reports the trigger word only. Time: about 2 hours, and 24 hours elapsed.
- **RS-O3 · Side by side.** Both collectors run for 2 hours on the personal PC under the load generator's schedule (P2-W6-T2's driver). Each has its own `SUBMETER_HOME`, so that each file keeps one writer and each instance lock is separate. Time: about 30 minutes attended. Each collector sees the other as an ordinary process, and the combined overhead doubles while both run, so this run judges agreement, not the budget.

**Gate RS.** Every number below except RS.3's tolerance and RS.7's agreement bound is an existing gate number of plan 6. RS.3 and RS.7 are numbers this proposal sets, and the owner sets them in the end.

| Item | Pass criterion | Where |
| --- | --- | --- |
| RS.1 | `ci.yml` concludes `success` on both runners: the seven Python checks and the Rust job (fmt, clippy, test, the fixed-rule check) | CI-W, CI-L |
| RS.2 | Every conformance case passes in both languages: 0 failures, 0 skips | CI-W, CI-L |
| RS.3 | For every recorded fixture of P2-O1 and P5-O1: the Rust pipeline's workload CPU and six terms per tick equal `expected.json`, and its raw rows equal the golden rows. Same key set in every table; integers equal; REAL values within 1e-9 × max(1, \|expected\|) (proposed) | CI-W, CI-L |
| RS.4 | Python's raw readers, the server's rollup, `why` and the soak checker read a Rust-written day file: same results as for the Python-written file of the same fixture; `PRAGMA integrity_check` ok | CI-W, CI-L |
| RS.5 | P0.9 repeated with the Rust collector: at 300 processes, with the bulk provider, at most 60 ms of CPU per tick at 2 s, at most 50 ms at 5 s, and at most 83,886,080 private bytes. Reported beside the Python figures of P0-O2 and P2-O2, with user and kernel time apart. The work PC gives its trigger word | Owner (RS-O2) |
| RS.6 | P2.1, P2.2, P2.3, P2.5, P2.6 and P2.7 run again, unchanged, with the Rust collector: the CI soak on both runners, 50 kill trials on each, the canary, and the owner's 24-hour soak | CI-W, CI-L, Owner |
| RS.7 | Side by side (RS-O3): for each workload over 1 CPU-s in a 10-minute window, the two collectors' CPU for that window agrees within max(2%, 0.1 CPU-s) (proposed). The P2.2 burners within the P2.2 bound in both | Owner |
| RS.8 | The fixed rules: RS.1's fixed-rule check, and 0 sockets and no elevated token at every soak sample (in RS.6) | CI, Owner |

## 6. Toolchain and dependencies on the owner's machines

Everything in this section that concerns tools outside the repository is to verify. Nothing here has been run.

### 6.1 Installing Rust without administrator rights

- **rustup.** Plan 8.2 says it installs per user (`docs/PLAN.md:2776`), into the user's profile. To verify: RS-O1 records any elevation prompt as the standard user.
- **The MSVC target** (`x86_64-pc-windows-msvc`), rustup's default on Windows, links with Microsoft's C++ build tools and the Windows SDK. Plan 8.2 suspects that their installer needs administrator rights (`docs/PLAN.md:2776`). To verify: rustup's Windows documentation and the Build Tools installer, run as the standard user in RS-O1.
- **The GNU target** (`x86_64-pc-windows-gnu`) may bring its own linker through rustup. Whether it does, and whether it can compile C code (SQLite, see 6.3) without a separate MinGW install, is to verify in RS-O1.
- **The simplest arrangement.** The build machine is Linux (Q1, `docs/STATUS.md:15`). Windows binaries are built and tested on CI-W, as every Windows-only task already is (`docs/PLAN.md:3339`). The owner's machines then need no toolchain at all, only the binary. Whether the `windows-2025` runner image has Rust and the MSVC tools preinstalled is to verify in the runner image's documentation. If it does not, a setup step is added, pinned by commit as `ci.yml`'s other actions are.

### 6.2 The work PC

**It needs a binary, not a toolchain.**

- Nothing is committed or pushed from it (`docs/STATUS.md` 7.10).
- A request to elevate there, or a block by its security software, stops the build (stop rules 4 and 5, `prompts/02-orchestration-prompt.md` section 1).
- The binary would be downloaded from the CI run's artefacts, inbound, and checked against a SHA-256 that the repository records.

**The main risk is an unsigned executable in a folder the user can write.**

- AppLocker or Device Guard may refuse it (K16, `docs/PLAN.md:2805`).
- Defender or SmartScreen may flag a downloaded file.
- Whether the policy that lets uv's `python.exe` run from the user's profile (checked by P0.10's AppLocker read) also lets an unsigned binary run is to verify. Publisher rules and path rules treat the two differently.
- This is a risk to name and a probe to run (RS-O1), never something to work round.
- If the work PC blocks the binary, the remedies are code signing or the employer's IT allow-listing it. Both are outside this build, so that becomes a decision for the owner.

The owner has said they may adopt and extend the finished version on the work PC (`docs/STATUS.md:371`). A toolchain there would then be the employer's decision, not this build's.

### 6.3 Crates likely needed

Each crate needs the owner's approval (`AGENTS.md:49`). Names and features are to verify against each crate's documentation when RS-W1-T3 is carded.

| Need | Likely crate | Note |
| --- | --- | --- |
| Windows API | `windows-sys` or `windows` (Microsoft's bindings) | NtQuerySystemInformation, PDH, Job Objects, GetProcessTimes, LockFileEx |
| SQLite | `rusqlite`, probably with its `bundled` feature, which compiles SQLite from C | The bundled build needs a C compiler on the build machine (to verify), which ties back to 6.1. Python's `sqlite3` reads the same file format, and contract item 1 is checked in RS.4 |
| Serialisation | `serde`, `serde_json` | Run files, `config show --json`, fixtures (Pydantic's `model_dump(mode="json")`, `docs/PLAN.md:2554`) |
| TOML | `toml` | Not needed if the collector takes its settings as JSON from Python (decision 6) |
| Regular expressions | `regex`; or `fancy-regex` if look-around is kept | The `regex` crate is believed not to support look-around or back-references (to verify), and `redact.py:27-29` uses look-around (V8) |
| Linux calls | `libc` or `rustix` | `flock`, `sysconf` for clock ticks. A hand-written `/proc` parser rather than a `procfs` crate keeps the list short |

Each crate brings crates of its own. The owner would approve the direct list, with the full set frozen in `Cargo.lock`. A supply-chain check (for example `cargo-deny` or `cargo-vet`) is an option to consider, not a requirement here.

### 6.4 CI, locating the binary, and two systems from one source

**CI.** A Rust job joins `ci.yml` on the runners it already pins: `windows-2025` and `ubuntu-24.04` (`docs/PLAN.md:2598`). The lead's message said `windows-latest` and `ubuntu-latest`; the proposal follows the pinned labels so that both languages run on one image. The job runs `cargo fmt --check`, `cargo clippy` with warnings as errors, `cargo test` and a release build kept as an artefact. The Python tests that drive the binary (RS-W2-T4, RS-W3-T2, RS-W4-T1) need that artefact, so the job order changes. `tests/test_project.py` reads `ci.yml` (`.github/workflows/ci.yml`, header comment) and changes with it.

**Finding and starting the binary.** Three ways, with the proposal's preference first:

1. **A path that `FileMap` names**, because `FileMap` is the only place a path is built (`src/submeter/store/files.py:3-6`). A setting `collector.implementation` (`python` or `rust`, default `python`) selects the collector. `daemon install` and `start` register whichever is chosen, and `doctor` shows which one ran. This adds a setting (decision 8).
2. **The binary inside the Python wheel**, through a build backend such as maturin (to verify that maturin can package a plain binary). Every `uv sync`, in every builder's working copy and on the work PC, would then need a Rust toolchain. That is the cost the owner's machines should not carry. Not recommended.
3. **A lookup on `PATH`.** Fragile, and opaque to `doctor`. Not recommended.

**Two systems from one source.** One crate, with `#[cfg(windows)]` and `#[cfg(target_os = "linux")]` modules behind one provider trait, as `providers.base` does for Python. The equivalent of `mypy --platform win32` on the Linux build machine would be `cargo check --target x86_64-pc-windows-gnu` or `-msvc` after `rustup target add`. Whether that works for a crate with a C build step (bundled SQLite) without a cross compiler is to verify. If it does not, CI-W stays the only proof for Windows code, as it is today for ctypes code.

**The lock.** Python locks one byte with `msvcrt.locking` on Windows (`files.py:196-199`). Which Win32 call that maps to, and whether a Rust `LockFileEx` on the same byte collides with it, is to verify. The cross-language test of contract item 12 checks it. On Linux both sides use `flock`.

## 7. Risks

Each risk ends with what would show it early.

| Id | Risk | Shows early as |
| --- | --- | --- |
| K-R1 | **Redaction and attribution drift between the two languages.** The Python copies stay for `rules test` and `top` (C1), so every later change must land twice. Python's `fnmatch`, `str.lower`, and `re` with look-around (`redact.py:27-29`, `rules.py:83-97`) have no exact Rust equivalents (to verify) | A conformance case passing in one language only (RS.2); a workload differing between `top` and the history for one process; P2.7's canary found only in Rust-written files |
| K-R2 | **SQLite from two languages.** Rust writes with its bundled SQLite and Python reads with its own. The versions differ, and a newer feature used by the writer (STRICT tables, for example) may not read in an older library (to verify which version each ships) | RS.4 failing; `PRAGMA integrity_check` other than ok in RS.6; a WAL checkpoint pattern different from the Python collector's in the soak monitor's `-wal` header figures (P2-W5-T4) |
| K-R3 | **Floating-point sums differ.** Both languages use IEEE 754 doubles, but the results depend on the order of operations and the method. `sampler.py:59` uses `sum()`, which since Python 3.12 is believed to use compensated summation (to verify in Python 3.12's "What's New"), while Rust's `Iterator::sum` adds in order. `rules.py:245` adds in the snapshot's order, while a Rust `HashMap` iterates in an unspecified order | RS.3 failing by a few ulps on REAL columns. That is why RS.3 states a tolerance and integers must match exactly. A failure larger than the tolerance is a real defect |
| K-R4 | **Building and shipping on a locked-down work PC.** An unsigned binary is refused or flagged; the MSVC build tools need elevation | RS-O1's word from the work PC; an elevation prompt in RS-O1 on the personal PC; a Defender ASR event or AppLocker refusal in the event log (P0.3's query run again) |
| K-R5 | **The "one language" property is lost.** The brief chose Python partly for "a codebase you can review yourself, and one typed language for a coding agent to keep consistent" (`docs/11-language.md:9`). Two toolchains is the cost the brief names for this option (`docs/11-language.md:16`) | The owner's own review time per Rust task; review rounds per Rust task against the Python average in `docs/STATUS.md` 11 |
| K-R6 | **Effort is larger than estimated.** Two of P0's script tasks ran to 989 and 1294 changed lines against size M (PD-001, PD-004 in `docs/STATUS.md` 9). Windows API code in Rust may run long in the same way | RS-W3-T2 or RS-W3-T3 past about 600 changed lines at review; a second round on more than half of RS-W2's tasks |
| K-R7 | **Rust does not fix the problem.** It removes only interpreter time; kernel time inside NtQuerySystemInformation and in file writes stays (`docs/PLAN.md:2712`). On the Linux review figures, the Python work after the snapshot was 20 of 36 ms with a direct reader, but with psutil the snapshot alone was 75 of 95 ms (`docs/11-language.md:9`; `docs/PLAN.md:2747`) | Probe 2's split in P0.9. See the reading below |
| K-R8 | **No psutil in Rust.** The bulk provider's fallback and the Linux reader must be written in Rust, and the Linux reader is component 05, which R151 puts after version 1 | RS-W3-T2's fallback test; RS-W3-T4's size; in timing (a), the R151 conflict (section 9) |
| K-R9 | **The settings intake doubles a validator,** if the collector parses TOML itself. `AGENTS.md:45` (refuse, never clamp) would then live in two places | A setting accepted by Rust and refused by `config check`, or the reverse |

**How probe 2's figures would show whether the rewrite is worth it** (K-R7). Let c, u and k be the tick's CPU, user time and kernel time at 300 processes with the bulk provider, from P0.9, with c = u + k. Let s be the raw store's share of the tick. The binding limit is 50 ms at 5 s (`docs/PLAN.md:2711`).

- **Rust is worth considering for the budget** if c is over 50 ms and k is well under 50 ms, so that removing most of u brings the tick inside. How much of u a Rust collector keeps is unknown here. The Linux figure only bounds the gain: at most the 20 ms of Python work after the snapshot on that machine.
- **Rust is not worth it for the budget** if k alone is at or over 50 ms (plan 8.2's "mostly kernel time" row, `docs/PLAN.md:2770`), or if c is under 50 ms with room left for the server and holders (K4, `docs/PLAN.md:2788`). It may still be worth it for memory, or for the later deep tracing the brief names as a reason to switch (`docs/11-language.md:25`).
- **Memory** is the case where Rust most likely helps. The Python collector's 35 MB unique memory [Linux] (`docs/PLAN.md:2742`) is mostly interpreter and libraries. How small a Rust collector is, is to verify: RS-O1 records the probe binary's private bytes.
- **What is still missing.** If the owner wants the Rust gain measured rather than bounded, a Rust spike of the parse and deltas alone, timed beside probe 2 on the personal PC, would give it. That is an S task plus 20 minutes of the owner's time, and only worth doing if the trigger fires or timing (b) is entered.

## 8. Decisions for the owner

Each decision is a recommendation and none is made. A cost in sessions uses plan 3.1's sizes (`docs/PLAN.md:228`): S and M are within one builder session and L is one whole session, plus one or two code reviews each.

1. **Adopt timing (b) as the expected path, with timing (a) handled as plan 8.2 and section 5.1 say.** Recommended. Costs nothing now.
2. **Conformance cases as data (V3).** Recommended: it is the strongest guard against K-R1 and is useful to version 1 by itself. Cost: one unplanned M task, test-only, after P3-W3-T4.
3. **Golden raw rows from the recorded fixtures (V4).** Recommended. Cost: a plan change to P2-W4-T3 (M, likely L) and P2-W6-T4 (S). No extra owner time in P2-O1.
4. **Write the contract down in version 1 (V5, V6 (b) to (d), V7).** This covers the raw DDL in `docs/06`, the escape rule, the format of `event.detail`, what the digests cover, and the collector's exit codes. Recommended. Cost: wording in the cards of P2-W1-T1, P2-W3-T1 and P2-W5-T1, about 100 lines of tests in all, or one extra S task in P2-W4. A plan change for the plan reviewer.
5. **One regular-expression dialect for `redact_patterns` (V8).** This changes the brief at `docs/08-configuration.md:102`. Recommended now rather than later, so that no pattern written under version 1 is refused afterwards. Cost: an S task in P3. The alternative is to keep Python's dialect and use `fancy-regex` in Rust, which is one more crate and its own edge cases (to verify).
6. **Settings reach the collector as validated JSON from `submeter config show --json`, plus a rules equivalent (V10),** not through a second TOML validator in Rust. Recommended. Cost: an S task in P3, and a short Python start before each collector start.
7. **Approve the Rust toolchain and the crate list of 6.3 at the entry to phase RS, not now.** Allow RS-O1 and its probe (RS-W0-T1, S) to run during version 1, on the personal PC. Run it on the work PC only if the owner judges that running a self-built, unsigned binary there is acceptable under the employer's policy; otherwise ask the employer's IT first. Cost: one S task and about 40 minutes of the owner's time.
8. **Locate the binary through a `FileMap` path and a `collector.implementation` setting (default `python`),** not through the wheel. Recommended. Cost: an M task in phase RS (RS-W4-T4), and a new setting in `docs/08`.
9. **The holder stays Python.** Recommended until a soak shows holders taking a material share of the budget. Cost: none now. V9's user and kernel split would show it.
10. **Keep the Python collector for one version after gate RS,** as the fallback when the bulk call fails, and on Linux if the owner prefers not to build component 05 in Rust yet. Recommended. Cost: two collectors maintained for that version, guarded by RS.2 and RS.3.
11. **Reword `AGENTS.md` at the entry to phase RS.** The lines concerned are "three at runtime" (`AGENTS.md:49`), the checks list (`:25-33`), and the layers rule, which does not apply to Rust (`:39`). `tests/test_fixed_rules.py`'s dependency check would change with them. Recommended at entry to RS, not now. Cost: an approval, and a new lead session afterwards (`docs/PLAN.md:3322`).
12. **Keep C1** (`top` takes its own snapshots). Recommended for now. Overturning it would let `top` read the collector's raw file and drop some Python providers, but `top` would then need the collector running. Cost: none.

**Estimate of effort.** This is an estimate, not a measurement.

**Timing (b).** Phase RS has 16 builder tasks plus the probe task RS-W0-T1: 1 S, 7 M and 9 L.

- **Basis:** plan 3.1's rule of at most one builder session per task (`docs/PLAN.md:3311`). That gives 17 builder sessions, 17 to 34 code reviews, 4 record reviews, 1 gate review and at least one plan review: about 40 to 57 agent runs.
- **Range:** given PD-001 and PD-004, and a language new to this codebase, I would plan for 17 to 30 builder sessions.
- **Elapsed time:** in `docs/STATUS.md` 11, a task took 1 h 29 min from dispatch to merge (P0-W1-T1, 06:02 to 07:31) and up to about 6 h with a size block (P0-W2-T2, 09:21 to 15:24). Wave P0-W2 ran from 09:21 to 15:26. Five waves at about 6 hours each is about 30 hours of build time.
- **Owner time:** about 3 hours, and 24 hours elapsed for the soak.

**Timing (a).** P2 grows from 23 tasks to about 26 to 30 (5.1 item 9), and one or two plan sessions with a plan review come first. The part of phase RS that version 1 would then not need, the Python collector's own P2 tasks, is saved.

## 9. Where this differs from the brief

None of these is settled here. Each is listed so that it is not picked quietly (`AGENTS.md:52-54`).

1. **"Share nothing but the database schema" and "nothing else changes"** (`docs/11-language.md:11`). Section 2.3 finds more crossing the boundary: settings and rules files, run files, pid and lock files, control files, logs, the format of event details, and the meaning of redaction and of the rules, which `top` and `rules test` share. The brief's aim holds only if those are pinned too (section 4).
2. **Three runtime dependencies** (`AGENTS.md:49`). This is checked by `tests/test_fixed_rules.py` (`docs/PLAN.md:397`). A Rust collector adds a toolchain and crates, and the rule needs rewording (decision 11).
3. **The checks list** (`AGENTS.md:25-33`) and the brief's "one typed language" (`docs/11-language.md:9`) both change if Rust code exists.
4. **`redact_patterns` are "regular expressions"** (`docs/08-configuration.md:102`) with no dialect named. The code uses Python's dialect, look-around included (`redact.py:27-29`). Fixing a dialect is a brief change (decision 5).
5. **The psutil fallback.** The build list gives the bulk provider "a psutil fallback" (`docs/13-build-list.md:14`). A Rust collector cannot use psutil, so its fallback is either Rust code or the Python collector (decision 10).
6. **R151 and I12.** These put the Linux `/proc` reader (component 05) after version 1 (`docs/review/02-rulings.md:132`, `:155`; `docs/PLAN.md:248`). A Rust collector on Linux needs one. In timing (b) that agrees with the ruling. In timing (a) it conflicts with a ruling and goes to the owner, unless Linux keeps the Python collector in version 1.
7. **Side by side.** RS-O3 runs two collectors at once on one machine. Each keeps one writer per file only because each has its own `SUBMETER_HOME`. The run judges agreement and not the overhead budget, which covers every Submeter process (`docs/17-build-prompt.md:299`) and would count both.
8. **A Rust extension inside the Python collector** (PyO3, built with maturin) is a middle way that the brief does not list (`docs/11-language.md:13-19`). It would remove interpreter time from parsing and deltas but not the interpreter's memory, and it would make every `uv sync` need a Rust toolchain. Not proposed. Named here only so that the owner knows it was considered.
9. **CI runner labels.** The lead's message asked for `windows-latest` and `ubuntu-latest`. The plan and `ci.yml` pin `windows-2025` and `ubuntu-24.04` (`docs/PLAN.md:2598`), and this proposal follows the pinned labels.
