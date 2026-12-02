# P0-W6a-T2 · The summary screen for P0-O2

## Identity

| Field | Value |
| --- | --- |
| Task | `P0-W6a-T2`, the summary screen for P0-O2 (unplanned) |
| Phase | P0, decision probes, CI and the baseline repairs (`docs/PLAN.md` 3.4) |
| Wave | P0-W6a, a wave inserted after P0-W6 and before gate P0 (prompt 5.2 step 3; `docs/PLAN.md` 5.3 note and 5.5), width 3; the other tasks of the wave: P0-W6a-T1, P0-W6a-T3 (the procedure P0-O2 follows, which runs this screen) |
| Plan entry | none: an unplanned task (`docs/PLAN.md` 5.5, which names it; prompt 5.2 step 3). Its row is in `docs/STATUS.md` section 10, "P0-W6a-T2, the summary screen for P0-O2", with its cause: card question CQ-17 (`docs/STATUS.md` 7.3), answered by the lead on 2026-12-02 16:29 with its default, "an unplanned task after P0-W6 extends the summary script of P0-W3-T4 before G0". What the screen is for is set by `docs/PLAN.md` 3.1 "Owner tasks", 6.2 step 4 and 6.4, and by the table under Provides of `docs/tasks/P0-O2.md` |
| Depends on | P0-W3-T4 (merged at `e6b2791`), which wrote the summary script this task extends; P0-W2-T2 (`5b34f5c`), P0-W5-T2 (`fd8cf91`) and P0-W6-T2 (`1eb8f70`), whose probes print the lines the screen reads. CQ-16 answered by the lead on 2026-12-02 16:29 (`docs/STATUS.md` 7.3), with CQ-27 below on how it is read. Not on P0-W6a-T3: that task's procedure uses only the file names and the command line this card fixes, not this script, so the two are built in one wave |
| Blocked by | none |
| Size | L, **past L: about 650 to 950 changed lines estimated** (`docs/PLAN.md` 3.1, Size: L is about 300 to 600). The estimate: the script `scripts/probes/owner_summary.py` +190 to 280 (four readers: the marked tests, probe 1, probe 2 with its evidence marks, probe 3 with its problem lines; P0-O2's item table with the `checks/` folder; the choice of items by folder; the header and closing lines; the docstring), the tests `tests/test_probe_owner_summary.py` +460 to 670 (the 11 rows under Tests first, with a clean P0-O2 folder of 16 inline files and the probes' tails, each sample line on a line of its own as ruff's formatter puts it). Compared with P0-W3-T4, the task this one extends and the most like it: it finished at 1201 changed lines (script +399, tests +736, procedure +66) for 14 items with five rules and the `icacls` reader; this task adds 16 items of which 11 reuse P0-W3-T4's readers, four new readers simpler than `icacls`, no procedure, and about two thirds of its tests. Its estimate was low by about 56% (700 to 770 against 1201); this one is written to that experience. **Kept whole**, for the reason PD-005 gave for P0-W3-T4 once plan review 004 round 2 had corrected it: a split by item exists and its parts could be checked alone (part A: P0-O2's item table with the `checks/` items, the `8-marked` reader, the platform check, Defender, the header and the choice of folder; part B: the three probe readers), as plan review 004 round 2 found for this same script under PD-005; but it would put two tasks on the same two files in back-to-back waves and make P0-O2 wait one more wave before G0, which would take P0 two waves past its plan, the limit of stop rule 9 (`docs/PLAN.md` 10.3 item 9). As an unplanned task past L it is the third case of `docs/PLAN.md` 3.1, Size, which needs a planning defect in `docs/STATUS.md` that the plan reviewer has read: **PD-009** (`docs/STATUS.md` section 9, recorded by the lead before dispatch; CQ-32): P0-O2's summary screen and its procedure were planned to no task, and this task is past L and kept whole, as P0-W3-T4 was under PD-005, because a split would put two tasks on the same two files in back-to-back waves and delay P0-O2 by a wave, two waves past P0's plan. For check 5 of prompt 3.5 this card says otherwise, under PD-009: **up to about 1,250 changed lines pass on size for this branch** (the estimate's upper end and about a third more, as for P0-W3-T4 after its build). The exception covers this task only and no other check |
| OS | either: the script and its tests are portable and pass on CI-W and CI-L. No new test is Windows-only; P0-W3-T4's one CI-W-only test (`test_a_folder_made_by_filemap_reads_pass_on_windows`) stays as it is. The screen itself is proved on the owner's two machines in P0-O2 |
| Branch | `task/P0-W6a-T2` |
| Base commit | Not on this card: B is in the dispatch message and in `docs/STATUS.md` (prompt 5.2 step 7) |

## Goal

P0-O2 ends, on each of the owner's two machines, with one screen that shows each item of P0-O2's summary table (`docs/tasks/P0-O2.md`, Provides) with its one word: `pass` or `fail`; for probe 2's trigger `fired` or `not fired`; for probe 3 `scheduled task` or `Run key`; or `unavailable` with the reason when the file cannot say or the run is not evidence. `uv run python scripts/probes/owner_summary.py docs/review/ground-windows/probes` computes every word from the files P0-O2 writes in that folder and its `checks/` folder, reads nothing else, writes nothing, and prints names as `replace_names.py` replaces them. On the work PC the owner reads the words off this screen and tells the lead; on the personal PC the same screen checks the run before the commit, and anyone can run it again on the pushed folder. The step-1 screen of P0-O1 (`... owner_summary.py docs/review/ground-windows/step1`) is unchanged. At B the script knows only P0-O1's 14 items.

## Advances

P0-O2 on the work PC, by word (`docs/PLAN.md` 3.1, Owner tasks; 6.2 step 4; `docs/STATUS.md` 7.10, 7.12). Card question CQ-17 (its answer) and CQ-16 (the probe 1 word). Through the words it shows: B1 (probe 1, R48, R69), B2 (probe 2's trigger, R79, I56), B3 (probe 3, R50), R126 (Defender), R137. No component of `docs/13-build-list.md`; a P0 probe script in `scripts/probes/` (plan choice C3, `docs/PLAN.md` 3.1, "Locations the brief does not give").

## Owns

- `scripts/probes/owner_summary.py`: changed
- `tests/test_probe_owner_summary.py`: changed (11 test functions added; the 16 of P0-W3-T4 unchanged)

No other task of P0-W6a owns either path (`docs/tasks/P0-W6a-T1.md`, Owns: five paths under `src/submeter/`, eight files under `tests/` none of which is `tests/test_probe_owner_summary.py`, `scripts/probes/restricted_share.py` and `scripts/mutation_check.py`; `docs/tasks/P0-W6a-T3.md`, Owns: `docs/review/ground-windows/probes-procedure.md` and `tests/test_probe_procedure.py`; `docs/PLAN.md` 4.4, P0-W6a). Nothing here is under an owner task's folder (`docs/review/ground-windows/step1/` of P0-O1, `docs/review/ground-windows/probes/` of P0-O2).

**The procedure file.** At `1eb8f70` neither `docs/tasks/P0-O2.md` nor `docs/PLAN.md` named a procedure file for P0-O2: the card's Work lists the steps, `docs/PLAN.md` 6.2 step 4 gives the check run's commands (the PowerShell function `Save`, which writes the output and then `exit=$LASTEXITCODE`, with no `$ ` line), and nothing gave the commands that save the probes' output in the form this screen reads, or the command that shows the screen (P0-O2's Work step 8 said only "Show the summary screen"; it now names this screen and the procedure of P0-W6a-T3). So this task owns no procedure file and writes none: P0-W6a-T3, in the same wave, writes `docs/review/ground-windows/probes-procedure.md` (CQ-31, answered by the lead). **This card fixes the file names, their shapes (Uses) and the command line that shows the screen, `uv run python scripts/probes/owner_summary.py docs/review/ground-windows/probes` (Provides)**; P0-W6a-T3's card copies them from here and its procedure uses them, without depending on this script. A change to any of them is a change to both cards.

Read, never changed: `scripts/probes/replace_names.py`, `scripts/probes/job_object.py`, `scripts/probes/autostart.py`, `scripts/probes/bulk_snapshot.py`, `docs/tasks/P0-O2.md`, `docs/PLAN.md`. Any other path is a change request (`docs/PLAN.md` 4.3).

## Reads

- This card; `AGENTS.md` (unavailable is never zero and never an estimate; anonymisation; the three fixed rules; no new dependency).
- `docs/tasks/P0-O2.md`: Provides (the files, and the summary table: item, word, read from, beside), Work (steps 1 to 9; which machine does what), Questions (CQ-16, CQ-17).
- `docs/tasks/P0-W3-T4.md`: Provides (rules 1 to 5, the screen, the exit code, what the script never does) and Tests first (the test style).
- `scripts/probes/owner_summary.py`, all of it (399 lines), and `tests/test_probe_owner_summary.py`, all of it: `load`, `PLANTED`, `write_folder`, the `summary` fixture, `screen`, `words`, `reason`.
- `docs/PLAN.md` 3.1 "Owner tasks"; 6.2 step 4 (the `Save` block and the paragraph "On the work PC ..."); 6.4 items P0.2 (b), P0.3, P0.8, P0.9, P0.10, P0.12 and the Procedure paragraph; 7.3 (inline fixtures).
- `docs/STATUS.md` 7.3, CQ-16 and CQ-17 with the lead's answers; 7.8, RQ-53, RQ-56 and RQ-58 (the lines each probe ends with; the "NOT evidence" mark); 7.12 (a work PC result stops the build too).
- What each probe prints at its end, as merged:
  - `scripts/probes/job_object.py`: `STANDS`, `STOP`, `OWNER` (lines 75-77), `decide` (178-196), `main` (1101-1129): the lines `decision rows (P0.12)`, `B1: <decision>`, `    reason: ...`, `breakaway record (step f): ...`, exit 0; off Windows `unavailable: Job Objects exist only on Windows. Run this on Windows.` and exit 2.
  - `scripts/probes/autostart.py`: `decision` (223-225) and `main` (291-374): `problem: ...` lines, then `summary (P0.10)` and six indented lines, then the last line `B3: scheduled task` or `B3: HKCU Run key`; exit 1 when any `problem:` line was printed, 0 otherwise; off Windows `unavailable: ...` and exit 2.
  - `scripts/probes/bulk_snapshot.py`: `elevated` (369-376), `describe_trigger` (493-500) and `main` (891-1089): the `running as: ` line (`a standard user`, `an administrator; this run is NOT evidence for a standard user`, or `unknown (the administrator check failed)`), the stand-in lines that end `a smoke run, not evidence)` (lines 1027 and 1076-1080), and the last line `trigger: fires: ...`, `trigger: does not fire: ...` or `trigger: not judged: ...`; exit 0, or 2 when no provider ran.
  - `scripts/platform_check.py` lines 201 and 210, the `administrator or root: ` and `<N> results, <M> failed` lines P0-W3-T4 reads; the Defender count line of `step1-procedure.md` step 4 (as P0-W3-T4 reads it).

## Uses

- The files P0-O2 writes under `docs/review/ground-windows/probes/` (P0-O2's card, Provides): `checks/0-commit.txt`, `checks/0-integrity.txt`, `checks/1-sync.txt` to `checks/7-pytest.txt` and `checks/8-marked.txt` (written by `Save` of `docs/PLAN.md` 6.2 step 4: the output, then `exit=<code>`, with no `$ ` line); `job-object-terminal.txt`, `job-object-vscode.txt`, `job-object-claude-code.txt`, `bulk-snapshot.txt`, `autostart.txt`, `platform-check.txt`, `defender-asr.txt`. Each may start with a `$ <command>` line and must end with a last non-empty line `exit=<code>`; UTF-8 with or without a byte-order mark or UTF-16 with one, CRLF or LF (a file saved from a shell that is not PowerShell, as Claude Code's may be, is UTF-8 without a mark and LF).
- P0-W3-T4's functions, unchanged in behaviour: `body`, `read_text`, `commit`, `check`, `integrity_level`, `platform_check`, `defender`, `render`'s layout, `main`'s name replacement; `replace_names.decode`, `plan`, `substitute`, `this_machine`.
- Standard library only. No `psutil`, nothing from `submeter`, no import of the probes: the script holds the probes' fixed strings itself, and the tests check them against the probes (`test_the_summary_reads_the_lines_the_probes_print`).

## Provides

`scripts/probes/owner_summary.py <folder>`. **When the folder's last part is `probes`** (as in `docs/review/ground-windows/probes`) the screen shows P0-O2's 16 items below; for any other folder it shows P0-O1's 14 items exactly as at B (CQ-30). The usage line and exit code 2 for a missing or non-folder argument are unchanged.

**The screen for P0-O2.** One header line, `P0-O2 summary of <folder>, <commit>` (the commit from `checks/0-commit.txt`, as `commit()` reads it, or `commit unavailable: <reason>`); a blank line; one line per item, in the order below, each with the word, the label, the file (as `checks/1-sync.txt` with a forward slash, or the file name) and, for every word other than `pass`, `not fired`, `scheduled task` or `Run key`, the reason; a blank line; then these three lines:

- `The start-up time (P0.14) has no pass mark and is not shown.`
- `A fail on probe 1 or a trigger that fired, whose reason says it stops the build, stops it: tell the lead now.`
- `Tell the lead the word on each line. On the work PC nothing from this machine is copied, committed or pushed.`

Every printed line goes through `replace_names.substitute` with this machine's names, as at B; no free text from a file is printed: only fixed words and reasons, numbers, the file names and the commit.

**Rule 1, the file**, first for every item, as at B: missing (`missing`), cannot be opened, cannot be decoded (`cannot be read as UTF-8 or UTF-16`), or no last non-empty line `exit=<code>` (`no exit= line: the step did not finish`) gives `unavailable` with that reason. A first line that starts `$ ` is never read as a result.

**The items** (labels as on the screen; the file in `probes/`):

| Label | File | Word |
| --- | --- | --- |
| `integrity level` | `checks/0-integrity.txt` | P0-W3-T4's `integrity_level`, unchanged |
| `check 1-sync` to `check 7-pytest` (seven lines) | `checks/1-sync.txt` to `checks/7-pytest.txt` | P0-W3-T4's `check`, unchanged: `exit=0` gives `pass`, any other code `fail` with `exit=<code>` |
| `check 8-marked` | `checks/8-marked.txt` | `exit=0` gives `pass`. `exit=5` gives `pass` when the file holds a pytest summary line whose only counts are deselected tests, such as `========== 295 deselected in 1.52s ==========` (optionally with `, <n> warnings`, and a time in pytest's forms, `1.52s` or `65.32s (0:01:05)`), as P0-O2's card says (`8-marked` "passes with `exit=0`, or `exit=5` with deselected tests only"); otherwise `exit=5` gives `fail` with `exit=5 and not only deselected tests`. Any other code gives `fail` with `exit=<code>` |
| `probe 1 in terminal`, `probe 1 in vscode`, `probe 1 in claude-code` | `job-object-terminal.txt`, `job-object-vscode.txt`, `job-object-claude-code.txt` | From the last line that starts `B1: ` (`job_object.py:1126`). `B1: the holder design stands` with `exit=0` gives `pass`. `B1: stop and ask` gives `fail`, whatever the exit code, with the reason `B1: stop and ask: step a or b failed; this stops the build; tell the lead now` (P0.8; stop rule 3). `B1: B1 goes to the owner` gives `fail`, whatever the exit code, with the reason `B1 goes to the owner: step d or h was not as expected; tell the lead`, which does not hold `stops the build` (CQ-16: "fail" for either other outcome; the label names the shell). `unavailable` otherwise: no `B1: ` line (reason `exit=<code> and no B1: line: run the probe again in this shell`), a `B1: ` line holding none of the three decisions, or `the holder design stands` with an exit code other than 0 (CQ-27) |
| `probe 2 trigger (B2)` | `bulk-snapshot.txt` | **Evidence first**: the run is evidence only when the file holds the line `running as: a standard user` and no line that holds `not evidence` in any case. Otherwise the word is `unavailable` whatever the trigger line says, with the reason `this run is not evidence (<an administrator ran it, or the account could not be checked, or a smoke run>); the trigger line reads <fires, does not fire, not judged or nothing>`, and, when it reads `fires`, also `; tell the lead now` (CQ-28; RQ-58). **Then**, from the last line that starts `trigger: ` (`bulk_snapshot.py:1088`, `describe_trigger` at 493-500): `trigger: fires: ...` gives `fired`, whatever the exit code, with the reason `the trigger fired: this stops the build; tell the lead now` (P0.9; stop rule 2); `trigger: does not fire: ...` with `exit=0` gives `not fired`; `trigger: not judged: ...` gives `unavailable` with `the trigger was not judged: run the probe again`; no `trigger: ` line gives `unavailable` with `exit=<code> and no trigger: line`; `does not fire` with an exit code other than 0 gives `unavailable`. There is no `fail` for this item |
| `probe 3 autostart (B3)` | `autostart.txt` | From the last line that starts `B3: ` (`autostart.py:373`). `B3: scheduled task` with `exit=0` gives `scheduled task`; `B3: HKCU Run key` with `exit=0` gives `Run key`. With an exit code other than 0 (the probe exits 1 when it printed a `problem:` line) the word is `unavailable`, with the reason `exit=<code> with <k> problem lines although B3 reads <scheduled task or Run key>; read autostart.txt on this machine`, and, when a line starts `problem: the delete FAILED`, also `; the probe's task was not deleted: remove \SubmeterAutostartProbe in Task Scheduler` (CQ-29). No `B3: ` line, or one holding neither decision, gives `unavailable` with `exit=<code> and no B3: line`. There is no `fail` for this item |
| `platform check` | `platform-check.txt` | P0-W3-T4's `platform_check`, unchanged |
| `Defender` | `defender-asr.txt` | P0-W3-T4's `defender`, unchanged (the step-1 procedure's query, run again after the probes: P0-O2's Work step 7) |

**Exit code** (CQ-19, extended): 0 when every item reads `pass`, `not fired`, `scheduled task` or `Run key` (and, for P0-O1's screen, `pass` or a B4 word as at B); 1 when any reads `fail`, `fired` or `unavailable`; 2 for a usage error. Every line is printed whatever the exit code.

**The command line** `uv run python scripts/probes/owner_summary.py docs/review/ground-windows/probes`, from the repository root, is the one P0-W6a-T3's procedure runs on both machines; this card fixes it.

**What it never does**, as at B: it writes no file, starts no process, opens no connection, changes nothing, imports nothing outside the standard library, and copies no free text from a file onto the screen (so no `problem:` text, path, account or process name from `autostart.txt` or `bulk-snapshot.txt`).

Later readers: the owner in P0-O2 on both machines (the work PC's words go to `docs/STATUS.md` section 5, table "Work PC results by word", `docs/PLAN.md` 6.2 step 4); the gate reviewer and the plan reviewer for P0.12, who may run the screen on the pushed folder.

## Work

1. **Tests first**, as under Tests first, in `tests/test_probe_owner_summary.py` only; push them alone (prompt 3.4 step 4).
2. **The readers**, as pure functions that take decoded text and return the word and its reason, like P0-W3-T4's, each wrapped by its rule 1 (`_finished` or the same pattern): the marked tests, probe 1, probe 2, probe 3. The probes' strings the readers match are constants in the script, with a comment naming the probe line each copies (`job_object.py:75-77`, `autostart.py:225`, `bulk_snapshot.py:495-497` and its `running as: ` lines).
3. **P0-O2's items**: a second item table beside `ITEMS`, with the `checks/` paths; the choice by the folder's last part (`probes`); the header and the three closing lines; the set of words that give exit 0. P0-O1's `ITEMS`, header, closing lines and words are not changed: P0-W3-T4's 16 tests pass unchanged.
4. **The docstring** says that the script serves both screens, which folder gives which, and the new words; the usage line stays as at B.
5. **docs/14**: none expected (`docs/14-baseline-modules.md` describes modules under `src/` and the test files; builder's choice to propose a line, named in the report).

Builder's choice, named in the report: the exact column layout (as at B: two spaces between columns, and no label or word holding two spaces running, because the tests split on them); the helper names; whether the two item tables share one `summarise`.

## Tests first

All in `tests/test_probe_owner_summary.py`, in the style of P0-W3-T4's tests: the script loaded by path with `load`; every input inline and made up in the shape the probe and P0-O2 write, with a comment naming the probe line or plan step it imitates (`docs/PLAN.md` 7.3); planted names only (`zelda`, `bluefin-lab`, `ACMECORP`); files only under `tmp_path`; the `summary` fixture for every test that calls `main`. The clean P0-O2 folder is written by a helper like `clean_files()`, in a folder named `probes`: the `checks/` files as `Save` writes them (no `$ ` line, UTF-8 with a byte-order mark, CRLF); `job-object-claude-code.txt` as a shell that is not PowerShell writes it (UTF-8 without a mark, LF, with a `$ ` line); the others with a `$ ` line, UTF-8 with a mark, CRLF. Every test runs on both systems.

| Test | Asserts | Fails at B because |
| --- | --- | --- |
| `::test_a_clean_probes_folder_reads_a_word_on_every_item` | A clean P0-O2 folder gives one line for each of the 16 labels, in order: `pass` on 14, `not fired` for probe 2, `scheduled task` for probe 3, no reason on any line; the file column shows `checks/1-sync.txt` for check 1; the header starts `P0-O2 summary of` and holds the first 12 digits of the commit in `checks/0-commit.txt`; the three closing lines are printed; exit code 0. The same files in a folder named `step1` give P0-O1's 14 labels and none of P0-O2's, so the folder's name chooses the items | the script has no P0-O2 items: a folder named `probes` gives P0-O1's 14 labels |
| `::test_the_marked_tests_pass_with_exit_0_or_only_deselected` | `checks/8-marked.txt`: `exit=0` with `3 passed` gives `pass`; `exit=5` with `========== 295 deselected in 1.52s ==========` gives `pass`; `exit=5` with `no tests ran in 0.01s` gives `fail` with `exit=5`; `exit=1` with `1 failed, 2 passed, 292 deselected` gives `fail` with `exit=1`; no `exit=` line gives `unavailable` | the script has no reader for `8-marked` |
| `::test_probe_1_reads_its_b1_line` | A file laid out as `job_object.py`'s `main` prints (header, step lines, `decision rows (P0.12)`, `B1: ...`, `    reason: ...`, `breakaway record (step f): ...`, `exit=0`): `the holder design stands` gives `pass`; `stop and ask` gives `fail` with `stops the build` in the reason; `B1 goes to the owner` gives `fail` without `stops the build`; the Linux file (`unavailable: Job Objects exist only on Windows. Run this on Windows.`, `exit=2`) gives `unavailable`; a traceback with `exit=1` and no `B1: ` line gives `unavailable`, never `fail`; `the holder design stands` with `exit=1` gives `unavailable`; the echoed `$ uv run python scripts/probes/job_object.py terminal` line alone with `exit=0` gives `unavailable` | the script has no probe 1 reader |
| `::test_probe_2_reads_its_trigger_line` | A file with `running as: a standard user` and, as its last line before `exit=0`, `trigger: does not fire: 12.3 ms per tick at 2 s (limit 60 ms), ...` gives `not fired`; `trigger: fires: 71.0 ms of CPU per tick at 2 s, over 60 ms (3% of one core)` gives `fired` with `stops the build` in the reason, also with `exit=1`; `trigger: not judged: the 300-process figures need two points` gives `unavailable`; no `trigger: ` line with `exit=1` gives `unavailable` | the script has no probe 2 reader |
| `::test_a_run_marked_not_evidence_never_reads_not_fired` | `running as: an administrator; this run is NOT evidence for a standard user` with `trigger: does not fire: ...` gives `unavailable` with `not evidence` in the reason, never `not fired`; the same with `trigger: fires: ...` gives `unavailable` with `fires` and `tell the lead now` in the reason; a standard user's file with the line `(the 1 s and 2 s runs stand in for 2 s and 5 s: a smoke run, not evidence)` gives `unavailable`; `running as: unknown (the administrator check failed)` gives `unavailable`; a file with no `running as: ` line gives `unavailable` | the script has no probe 2 reader |
| `::test_probe_3_reads_its_b3_line` | A file laid out as `autostart.py`'s `main` prints its end (`summary (P0.10)`, `  /Create exit: 0`, `  /Query exit: 0`, `  settings matching: 8 of 8`, `  /Run exit: 0`, `  /Run wrote its marker file: yes, 1.5 s`, `  /Delete exit: 0`, `B3: scheduled task`, `exit=0`) gives `scheduled task`; `/Create exit: 1` with `B3: HKCU Run key` and `exit=0` gives `Run key`; `problem: the delete FAILED: remove \SubmeterAutostartProbe in Task Scheduler` with `B3: scheduled task` and `exit=1` gives `unavailable` with `1 problem lines` and `remove \SubmeterAutostartProbe` in the reason; a `problem: the marker folder was not removed: C:\Users\zelda\AppData\Local\Temp\x` line gives a reason that holds neither `zelda` nor `AppData`; the Linux file (`unavailable: Task Scheduler exists only on Windows. Run this on Windows.`, `exit=2`) gives `unavailable` | the script has no probe 3 reader |
| `::test_the_summary_reads_the_lines_the_probes_print` | The probes, loaded by path with `load`: `f"B1: {job_object.STANDS}"`, `STOP` and `OWNER` give `pass`, `fail`, `fail`; `f"B3: {autostart.decision(0)}"` and `decision(1)` give `scheduled task` and `Run key`; `bulk_snapshot.describe_trigger(bulk_snapshot.trigger(10.0, 5.0, 1e6))` gives `not fired` and `trigger(100.0, 5.0, 1e6)` gives `fired`, each in a standard user's file; `bulk_snapshot.py`, read as text, still holds `running as: a standard user`, `this run is NOT evidence for a standard user` and `a smoke run, not evidence`. So a later change to a line the screen reads fails a check | the script has no reader for any of them |
| `::test_the_files_read_are_those_the_plan_and_p0_o2_name` | Every file name the P0-O2 items read outside `checks/` appears in `docs/tasks/P0-O2.md`'s Provides; every `checks/` name, without `.txt`, appears as `Save <name>` in `docs/PLAN.md` 6.2 step 4's block (read as text) | the script has no P0-O2 items |
| `::test_a_missing_or_unfinished_probes_file_is_unavailable` | With `bulk-snapshot.txt` deleted, the probe 2 line reads `unavailable` with `missing`; with `job-object-vscode.txt` cut before its `exit=` line, `unavailable` with `no exit= line`; with `checks/` removed, the nine `checks/` items read `unavailable` with `missing` and the header reads `commit unavailable`; none of them reads `pass`, `fail`, `fired` or a B3 word; exit code 1 | the script has no P0-O2 items |
| `::test_the_probes_screen_never_shows_a_name` | Run through `main` on a `probes` folder whose path holds the planted home folder and user name, with `this_machine` replaced by the planted names, and whose `autostart.txt` holds `user: ACMECORP\zelda` and a planted folder in its `problem:` line: standard output holds `<home>` or `<user>` and none of `zelda`, `bluefin` or `acmecorp`, in any case | the script has no P0-O2 items, so `autostart.txt` is not read |
| `::test_the_probes_screen_exit_codes` | `main` returns 0 for the clean folder; 0 with `B3: HKCU Run key`; 1 when the trigger `fired`; 1 when probe 1 reads `fail`; 1 when one item is `unavailable`; 2 with a usage line for no argument | the script has no P0-O2 items |

The first commit after B changes `tests/test_probe_owner_summary.py` and nothing else (prompt 3.4 step 4). Its CI run must show what `docs/PLAN.md` 7.2 step 1 expects: mypy errors, if any, only in that file; the failed or errored tests exactly the 11 above, on both runners; every other test passed (P0-W3-T4's 16 included, the CI-W-only one skipped on CI-L).

## Acceptance

Run in the builder's working copy at the branch tip.

1. `uv run pytest tests/test_probe_owner_summary.py -q -rfEs` → on Linux `26 passed, 1 skipped` (the skip names Windows), on Windows `27 passed` (more if a test is parametrised; the report names the count); no `failed`, no `error`.
2. The seven checks of `AGENTS.md`, each exit 0, with the system named. The CI run of the last change commit passes in checks-windows and checks-linux.
3. Ownership: `git diff --name-only <B>..HEAD` → only `scripts/probes/owner_summary.py` and `tests/test_probe_owner_summary.py`.
4. Tests first: `git diff --name-only <B> <test-only commit>` → only `tests/test_probe_owner_summary.py`; its CI run as under Tests first.
5. Usage unchanged: `uv run python scripts/probes/owner_summary.py; echo "exit=$?"` → the usage line and `exit=2`; the same with `no-such-folder` → the usage line and `exit=2`.
6. Standard library only: `grep -n -E '^\s*(import|from) ' scripts/probes/owner_summary.py` → only modules of the standard library (no `psutil`, no `submeter`, no probe, no `socket`, `http`, `urllib`, `ssl`, `subprocess`).
7. P0-O1's screen unchanged: `git diff <B> HEAD -- tests/test_probe_owner_summary.py | grep -E '^-[^-]'` → prints nothing (no line of P0-W3-T4's tests removed or changed).
8. Line endings: `git ls-files --eol scripts/probes/owner_summary.py tests/test_probe_owner_summary.py` → `i/lf` for each.

## Gate evidence

By word, for the work PC (`docs/PLAN.md` 6.2 step 4; 3.1, Owner tasks): P0.2 (b) (integrity level, the checks, the marked tests, the platform check), P0.3 (Defender after the probes), P0.8 (probe 1 in each shell), P0.9 (probe 2's trigger), P0.10 (probe 3). The words on this screen are what the owner gives the lead for the table "Work PC results by word" in `docs/STATUS.md` section 5, which the gate reviewer reads beside the personal PC's files, and the B2 and B3 words are those P0.12 records beside the personal PC's rows. On the personal PC the screen is a check before the commit; the evidence there is the files.

## Rules that bear on this task

- Fixed rule 1 (observe only): the script only reads files.
- Fixed rule 2 (no administrator rights): nothing runs elevated; a probe 2 run the probe marks as an administrator's is never shown as a result (`unavailable`, "not evidence"), and the integrity and platform-check items report an elevated window as `fail`, as at B.
- Fixed rule 3 (nothing leaves the machine): the script opens no connection; on the work PC only the owner's words leave the machine (`docs/STATUS.md` 7.10), and the screen's last line says so.
- `AGENTS.md`, unavailable never zero and never an estimate: a file that cannot say, or a run that is not evidence, gives `unavailable` with the reason, never a guessed word.
- `AGENTS.md`, anonymisation: test inputs use planted made-up names only; the screen passes every line through `replace_names.py`'s replacement and copies no free text from the files.
- `AGENTS.md`, no new dependency: standard library only.
- Prompt section 1, stop rules 2 and 3 (`docs/STATUS.md` 7.12): a trigger that fires, or probe 1's step a or b failing, on either machine, stops the build; the reasons say so in fixed words, and only those two say `stops the build` (with P0-W3-T4's Defender reason for events naming python.exe, stop rule 5). Stop rules 4 and 5 (a request to elevate, a block by security software) are for the owner's procedure, not this screen.
- `docs/PLAN.md` 6.4, P0.12, and CQ-15: where the work PC's B3 word differs from the personal PC's file, the owner rules at the gate; this task decides nothing.
- `docs/PLAN.md` 4.1 rule 5: this card, `docs/tasks/P0-O2.md` and `docs/PLAN.md` are the lead's; the builder changes none of them. The probes are read and loaded by the tests, never changed: if a line the screen reads differs on `main` from this card, the builder reports it under "Questions for the lead".

## Questions for the lead

New with this card: CQ-27 to CQ-32, numbered after those of `docs/tasks/P0-W6a-T1.md` (CQ-24 to CQ-26), all answered by the lead on 2026-12-02 and recorded by the lead in `docs/STATUS.md` 7.3 under these ids. The card is written for the answers.

- `CQ-27` (answered: the default): how probe 1's word is read. CQ-16's first wording said "pass" means "steps a to e of probe 1 all held", looser than the probe, whose "holder design stands" is steps a and b passing and steps d and h as expected (`job_object.py:178-196`; `docs/PLAN.md` 6.4, P0.8). Answer: the screen reads the probe's own `B1: ` line, as P0-O2's card says, and the lead corrects CQ-16 in `docs/STATUS.md` to "'pass' means the probe's B1 line says the holder design stands". Step a or b failing (`B1: stop and ask`) still stops the build on either machine, and the screen shows it with the fixed words `tell the lead now` (Provides, the probe 1 row; `test_probe_1_reads_its_b1_line`).
- `CQ-28` (answered: the default): probe 2's word when the probe marks its run as not evidence (an administrator's run, a smoke run with stand-in intervals) or cannot tell (`running as: unknown`). Answer: `unavailable`, the reason naming why and what the trigger line read, with `tell the lead now` when it fired (Provides, the probe 2 row).
- `CQ-29` (answered: the default): probe 3's word when the probe exits 1 after printing `problem:` lines but still prints its B3 line. Answer: `unavailable`, with the B3 reading and the problem count in the reason, and the fixed instruction to remove the task when its delete failed (Provides, the probe 3 row).
- `CQ-30` (answered: the default): how the script tells P0-O2's folder from P0-O1's. Answer: by the folder's last part, `probes`.
- `CQ-31` (answered: a third task): P0-O2 had no procedure file. Answer: the unplanned task P0-W6a-T3, in this wave, writes `docs/review/ground-windows/probes-procedure.md` for both machines, with the commands that save each output under the names this card fixes and show this screen (`docs/tasks/P0-W6a-T3.md`). This task writes no procedure; see Owns, "The procedure file".
- `CQ-32` (answered): the size. Answer: the lead records planning defect PD-009 in `docs/STATUS.md` before dispatch (P0-O2's summary screen and its procedure were planned to no task; this task is past L and kept whole, as P0-W3-T4 was under PD-005: a split by item exists and its parts could be checked alone (part A: P0-O2's item table with the `checks/` items, the `8-marked` reader, the platform check, Defender, the header and the choice of folder; part B: the three probe readers), as plan review 004 round 2 found for this same script under PD-005; but it would put two tasks on the same two files in back-to-back waves and make P0-O2 wait one more wave before G0, which would take P0 two waves past its plan, the limit of stop rule 9 (`docs/PLAN.md` 10.3 item 9)), and the plan reviewer reads it with the cards. The Size row names PD-009 beside the figure of about 1,250 changed lines for check 5.

## Review notes

### Round 1

- Reviewer agent id: a2ebed510ff0d91f2
- Date: 2026-12-02 17:37
- Verdict: PASS
- Reply (word for word):

> PASS
>
> Review of P0-W6a-T2, round 1. Branch origin/task/P0-W6a-T2 at 41fa114 (the report commit, which is empty). Base B is 6e94aec. Checks were run on Linux in my own working copy: /code/submeter-pc-monitor/submeter-pc-monitor-extract/.claude/worktrees/agent-a2ebed510ff0d91f2, detached at 41fa114.
>
> 1. Ownership: pass. `git diff --name-only 6e94aec origin/task/P0-W6a-T2` lists only `scripts/probes/owner_summary.py` and `tests/test_probe_owner_summary.py`. Both are on the card's Owns list. `pyproject.toml` and `uv.lock` are untouched.
>
> 2. Tests first: pass.
>    - The first commit after B is 7992904. `git diff --name-only 6e94aec 7992904` lists only `tests/test_probe_owner_summary.py`.
>    - CI run 46985386919 (headSha 7992904) failed as `docs/PLAN.md` 7.2 step 1 expects. On both checks-windows and checks-linux, ruff, format and the three mypy steps passed; only pytest failed.
>    - Exactly the 11 tests the card names failed, as AttributeError, KeyError or assertion failures, none of them as errors: checks-windows "11 failed, 296 passed, 3 skipped", checks-linux "11 failed, 295 passed, 4 skipped".
>    - `git diff 7992904 HEAD --stat` touches only `scripts/probes/owner_summary.py`, so the tests did not change after the test-only commit.
>    - CI run 46985842288 (headSha fa23a72, the last change commit) succeeded in both jobs: checks-windows "307 passed, 3 skipped", checks-linux "306 passed, 4 skipped" (the skip is the Windows-only test at :721).
>
> 3. Acceptance: pass for all eight commands on the card.
>    - A1: `uv run pytest tests/test_probe_owner_summary.py -q -rfEs` gave "26 passed, 1 skipped". The skip names Windows ("icacls and Windows folder lists exist only on Windows").
>    - A2: the seven AGENTS.md checks all passed. `uv sync` ok; `ruff check` "All checks passed!"; `ruff format --check` "188 files already formatted"; each of the three mypy runs "Success: no issues found in 58 source files"; `uv run pytest` "306 passed, 4 skipped". CI for fa23a72 succeeded on both runners, as in check 2.
>    - A3 and A4: as in checks 1 and 2.
>    - A5: with no argument, and with `no-such-folder`, the script printed "usage: owner_summary.py <folder>   (the folder must exist)" and exit=2.
>    - A6: the `grep` for imports shows only `__future__`, `importlib.util`, `os`, `re`, `sys`, `collections.abc`, `pathlib`, `types` and `typing`.
>    - A7: `git diff 6e94aec HEAD -- tests/test_probe_owner_summary.py | grep -E '^-[^-]'` printed nothing (grep exit 1).
>    - A8: `git ls-files --eol` shows i/lf for both files.
>
> 4. Rules: pass.
>    - Fixed rules: the script only reads files. It imports no network or subprocess module and writes nothing. Every line it prints still goes through `replace_names.substitute`, as at B.
>    - Copying no free text from the files: the probe 3 reason holds only a count and fixed words. `test_probe_3_reads_its_b3_line` and `test_the_probes_screen_never_shows_a_name` check that "zelda" and "AppData" are absent.
>    - Unavailable is never zero or a guess: a missing or unfinished file, a run that is not evidence, a non-zero exit and an unknown decision all give `unavailable` with a reason.
>    - The reasons and constants match the card's Provides table word for word.
>    - I checked the probe strings against the merged probes: `job_object.py` STANDS, STOP and OWNER at :75-77; `autostart.py` :345, :363 and :373; `bulk_snapshot.py` :923-927, :1071, :1078-1079, :1085 and :495-497.
>    - The 8-marked reader uses fullmatch (`_matches`), so "3 passed, 295 deselected" with exit=5 gives `fail`, as the card requires.
>    - Tests use only the planted names; a grep of the test diff for this machine's user and host name found 0 matches.
>    - There is no new dependency, and the task has no gate harness.
>
> 5. Line endings and size: pass. Both files are i/lf. The diff stat is "217 ++++++++++++++++--" on the script and "+453" on the tests: 653 insertions and 17 deletions, 670 changed lines in all, and no file rewritten whole. That is above about 600, but within the 1,250 the card's Size row allows for this branch under PD-009.
>
> 6. Report: pass. `git log -1 --format=%B origin/task/P0-W6a-T2` has every heading of 3.4.1, in order: Report, Base commit / Branch / Working copy, Round, Test-only commit, Change commits, Checks (Linux), CI, Files changed, docs/14, Change requests, Questions for the lead, Timings, Processes stopped. "docs/14: none" matches the card, which expects no docs/14 change for a script under `scripts/probes/`.
>
> Nothing was committed or pushed, and no fault was planted. `git status --porcelain` in my working copy prints nothing; the only state changes are the detached HEAD at 41fa114 and the `uv sync` environment.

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
