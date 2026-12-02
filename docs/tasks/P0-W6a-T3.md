# P0-W6a-T3 · The procedure for P0-O2

## Identity

| Field | Value |
| --- | --- |
| Task | `P0-W6a-T3`, the procedure for P0-O2 (unplanned) |
| Phase | P0, decision probes, CI and the baseline repairs (`docs/PLAN.md` 3.4) |
| Wave | P0-W6a, a wave inserted after P0-W6 and before gate P0 (prompt 5.2 step 3; `docs/PLAN.md` 5.3 note and 5.5), width 3; the other tasks of the wave: P0-W6a-T1, P0-W6a-T2 |
| Plan entry | none: an unplanned task (`docs/PLAN.md` 5.5, which names it; prompt 5.2 step 3). Its cause is card question CQ-31 (`docs/tasks/P0-W6a-T2.md`, Questions), answered by the lead on 2026-12-02: P0-O2 has no procedure file, so nothing gives the commands that save its output in the form the summary screen reads, and the lead put that work in a third task of P0-W6a. Its row in `docs/STATUS.md` section 10 and planning defect PD-009 (section 9: P0-O2's summary screen and its procedure were planned to no task) are recorded by the lead. What the procedure is for is set by `docs/tasks/P0-O2.md` (Work, Provides), `docs/PLAN.md` 3.1 "Owner tasks", 6.2 step 4 and 6.4 |
| Depends on | none among the tasks of P0-W6a. The procedure uses only what `docs/tasks/P0-W6a-T2.md` fixes on its card (the file names and shapes, its Uses; the command line that shows the screen, its Provides), never P0-W6a-T2's code, so the two are built in one wave. It runs the probes of P0-W2-T2 (`5b34f5c`), P0-W5-T2 (`fd8cf91`) and P0-W6-T2 (`1eb8f70`), `scripts/platform_check.py` and `scripts/probes/replace_names.py` as merged |
| Blocked by | none (B16 decided 2026-11-26: probe 1 skips step f when node or bash is absent, and nothing is installed for it; `docs/STATUS.md` section 6) |
| Size | L, **past L at the upper end: about 500 to 630 changed lines estimated** (`docs/PLAN.md` 3.1, Size: L is about 300 to 600) in two new files: the procedure about 200 to 280, the tests about 300 to 350. Compared with the procedure part of P0-W3-T4, 66 changed lines (a summary step and the work-PC ending added to an existing procedure, with a guarded clean-up in step 0), and its two procedure tests with their helpers `fenced_blocks` and `heading`, about 100 lines of `tests/test_probe_owner_summary.py` (lines 605-718): this task writes a whole procedure of ten steps with both endings, about three to four times that procedure part, and seven procedure tests where P0-W3-T4 had two, which at that rate is about 300 to 350 lines (the first estimate of 170 to 250 was low by this card's own comparison, plan review 013). For scale, `step1-procedure.md` was 344 lines when P0-W1-T2 wrote it for eleven steps (PD-001); P0-O2 has fewer steps, but three shells, two forms of the Claude Code line and a personal-PC-only step. **Kept whole** under planning defect PD-009 (`docs/STATUS.md` section 9, recorded by the lead before dispatch; the third case of `docs/PLAN.md` 3.1, Size): it is one procedure file and its one test file, and a split would be a second task on the same two files a wave later, which would make P0-O2 wait one more wave before G0 and take P0 two waves past its plan, the limit of stop rule 9 (`docs/PLAN.md` 10.3 item 9), as for P0-W6a-T2. For check 5 of prompt 3.5 this card says otherwise: **up to about 850 changed lines pass on size for this branch** (the estimate's upper end and about a third more, as the other re-sized P0 cards give). The exception covers this task only and no other check |
| OS | either: the tests read text and pass on CI-W and CI-L. The procedure itself is proved on the owner's two machines in P0-O2 |
| Branch | `task/P0-W6a-T3` |
| Base commit | Not on this card: B is in the dispatch message and in `docs/STATUS.md` (prompt 5.2 step 7) |

## Goal

P0-O2 gets the procedure P0-O1 has: one file, `docs/review/ground-windows/probes-procedure.md`, that the owner follows on the personal Windows 11 PC and then on the work PC, at the gate commit G0. It runs the check run of `docs/PLAN.md` 6.2 step 4, the three probes (probe 1 in Windows Terminal, the VS Code terminal and Claude Code's shell), the second platform check, the start-up timing (personal PC only) and the Defender query again; it saves each output under the name P0-W6a-T2's card fixes, in UTF-8, with a first line `$ <command>` and a last line `exit=<code>`; it shows the summary screen; and it ends on the work PC with one word per item told to the lead and no branch, commit or push, and on the personal PC with the name replacement, the name check, and the commit and push of `owner/P0-O2`. Seven tests read its text and fail when a file name, a command, the order of the endings or the absence of elevation drifts. At B neither file exists.

## Advances

P0-O2 (`docs/PLAN.md` 3.4; gate items P0.2 (b), P0.3, P0.8, P0.9, P0.10, P0.14) on both machines; CQ-31. Through the files it saves: B1 (R48, R69), B2 (R76, R78, R79, I56), B3 (R50), R126 (Defender), R137. No component of `docs/13-build-list.md`; a procedure beside `step1-procedure.md` (plan choice C3 for where P0's probe material lives, `docs/PLAN.md` 3.1).

## Owns

- `docs/review/ground-windows/probes-procedure.md`: created
- `tests/test_probe_procedure.py`: created

No other task of P0-W6a owns either path (`docs/tasks/P0-W6a-T1.md`, Owns: sixteen paths under `src/submeter/`, `tests/` and `scripts/`, none of them these; `docs/tasks/P0-W6a-T2.md`, Owns: `scripts/probes/owner_summary.py` and `tests/test_probe_owner_summary.py`; `docs/PLAN.md` 4.4, P0-W6a). The procedure is beside the owner's folder `docs/review/ground-windows/probes/`, not under it (`docs/PLAN.md` 4.1 rule 1: no builder task owns anything under an owner task's folder), and no file under `probes/` is created here.

Read, never changed: `docs/review/ground-windows/step1-procedure.md`, `docs/tasks/P0-O2.md`, `docs/tasks/P0-W6a-T2.md`, `docs/PLAN.md`, the probes and `scripts/probes/replace_names.py`. Any other path is a change request (`docs/PLAN.md` 4.3).

## Reads

- This card; `AGENTS.md` (the three fixed rules; anonymisation; a change starts with a failing test).
- `docs/tasks/P0-O2.md`: Goal, Provides (the files and the summary table), Work 1 to 9 (what each machine runs, and what stops the build), Rules.
- `docs/tasks/P0-W6a-T2.md`: Uses (the file names and their shapes) and Provides (the 16 items, the command line `uv run python scripts/probes/owner_summary.py docs/review/ground-windows/probes`, the words). This card copies them under Provides; P0-W6a-T2's card is where they are fixed.
- `docs/review/ground-windows/step1-procedure.md`, all of it: the model. Its opening (two machines), the rules for every step (lines 12-18), step 0 (the restart note, the work-PC clean-up, the setup block with `Run`, lines 20-70), step 4 (the Defender query, lines 109-128), step 11 and the work-PC ending (lines 302-340), step 12 (lines 342-376) and the file table (lines 378-398).
- `docs/tasks/P0-W3-T4.md`, Work 3 (how the work-PC path and the restore lines were specified) and `tests/test_probe_owner_summary.py` lines 605-718 (`test_the_procedure_runs_the_summary_on_the_files_it_writes`, `fenced_blocks`, `heading`, `test_the_work_pc_path_commits_nothing`): the way to test a procedure's text, followed here.
- `docs/tasks/P0-O1.md`, Work items 5 and 9 (Defender; a request to elevate or a block by security software stops the build): the model for the stop lines.
- `docs/PLAN.md` 3.1 "Owner tasks"; 6.2 step 4 (the `Save` block: the check run's commands and names; the commit block; the paragraph "On the work PC ..."); 6.4 items P0.2 (b), P0.3, P0.8, P0.9, P0.10, P0.14.
- How each probe is run: `scripts/probes/job_object.py` lines 3-7 (`uv run python scripts/probes/job_object.py terminal`, `vscode`, `claude-code`); `scripts/probes/bulk_snapshot.py` lines 3-5 (about 80 minutes); `scripts/probes/autostart.py` lines 3-5.
- `docs/reference/claude-code-notes.md` line 8: with Git for Windows, Claude Code runs shell commands through Git Bash; without it, through its PowerShell tool.
- `docs/STATUS.md` 7.10 and 7.12 (the two machines; a work PC result stops the build too) and 7.16 item 3 (the personal PC's account is an administrator account, run normally, never elevated).

## Uses

- The function `Run` of `step1-procedure.md` step 0 (lines 52-69), copied: it writes `$ <command>` first, the output, then `exit=<code>`, and each step pipes it into `Out-File -Encoding utf8`. Windows PowerShell 5.1 writes UTF-16 with a bare `>`, so no PowerShell line here uses `>` (`docs/PLAN.md` 6.2 step 4).
- The check run's commands and names, exactly as `docs/PLAN.md` 6.2 step 4's `Save` block gives them, saved through `Run` (so with a `$ ` line, which `Save` does not write; the summary screen reads both, P0-W6a-T2 Uses).
- The Defender query of `step1-procedure.md` step 4, with the start time taken before probe 1.
- The probes, `scripts/platform_check.py`, `scripts/probes/replace_names.py` and the summary command, as run from the repository root.

## Provides

`docs/review/ground-windows/probes-procedure.md`, Markdown, LF line endings, PowerShell blocks fenced as `powershell` and the one bash line fenced as `bash`. It has these headings, in this order, which the tests read:

- `# P0-O2 on the Windows machines: the three probes and a second platform check`, then an opening that names the two machines and what each does, as `step1-procedure.md` lines 3-10 do, and the rules for every step (a PowerShell window started normally, not "Run as administrator"; paste the blocks in order from the repository root; every file through `Out-File -Encoding utf8`, never `>` in PowerShell; every file starts with `$ <command>` and ends with `exit=<code>`; a failing step keeps its file and the run goes on, except where a stop is named).
- `## 0. Set up`: the checkout of G0 (`git fetch origin`; `git switch --detach <G0, the commit the lead names>`; `git status --short` must print nothing on a first run); a restart note for the work PC that says to run the restore lines of the work-PC ending first (the phrase `restore lines`); the setup block, which sets the console and Python to UTF-8 as `step1-procedure.md` lines 43-45 do, sets `$d = "docs\review\ground-windows\probes"`, makes `$d` and `$d\checks`, and defines `Run`. It says the setup block is pasted again in every new PowerShell window the run uses (the VS Code terminal of step 2), and again after a window was closed.
- `## 1. The check run`: one `Run { <command> } | Out-File -Encoding utf8 "$d\checks\<name>.txt"` line for each `Save <name> { <command> }` line of `docs/PLAN.md` 6.2 step 4, with the same name and the same command: `0-commit`, `0-integrity`, `1-sync` to `7-pytest`, `8-marked`. The text says `0-integrity.txt` must read `Medium Mandatory Level` and that `High` means the window is elevated and the run does not count; that each check should end `exit=0`; and that `8-marked` may end `exit=5` when every test is deselected.
- `## 2. Probe 1 in three shells`: first the start time, `Run { (Get-Date).ToString("o") } | Out-File -Encoding utf8 "$d\probes-start.txt"`, which step 7 searches from (a file of this procedure's own, as `platform-check-start.txt` is step 1's); then three runs of `uv run python scripts/probes/job_object.py <shell>`, saved as `job-object-terminal.txt` (in Windows Terminal), `job-object-vscode.txt` (in the VS Code terminal, opened in the clone, after pasting the setup block there) and `job-object-claude-code.txt` (typed by the owner's own hand at Claude Code's `!` prompt, started in the clone's root; no agent runs it). Step 2's text says that VS Code and Claude Code are each started normally, from the Start menu or a PowerShell window started normally, never with "Run as administrator", and are closed and started again normally if they were not. This matters because each terminal has the rights of the program it runs in, and neither probe 1 nor the summary screen shows elevation: an elevated VS Code or Claude Code on an administrator account (the personal PC's account is one, `docs/STATUS.md` 7.16 item 3) would give probe 1 a `pass` from a run that is not evidence for a standard user. Only the PowerShell window has `checks/0-integrity.txt` to show it. For Claude Code two self-contained one-line forms, because its shell is Git Bash where Git for Windows is installed and its PowerShell tool otherwise (`docs/reference/claude-code-notes.md:8`): in a `bash` block, `{ echo '$ uv run python scripts/probes/job_object.py claude-code'; uv run python scripts/probes/job_object.py claude-code; echo "exit=$?"; } > docs/review/ground-windows/probes/job-object-claude-code.txt 2>&1` (bash writes UTF-8); and in a `powershell` block, a one-line form that writes the `$ ` line, the output and `exit=$LASTEXITCODE` through `Out-File -Encoding utf8` without `Run` (builder's choice of its exact text). Nothing is installed for step f: where node or bash is absent the probe skips step f and says so (B16). The text says that a `B1: stop and ask` line in any shell, on either machine, stops the build: tell the lead now (`docs/PLAN.md` 6.4, P0.8; stop rule 3).
- `## 3. Probe 2: the bulk snapshot`: `Run { uv run python scripts/probes/bulk_snapshot.py }` into `bulk-snapshot.txt`. About 80 minutes; leave the machine at its usual load and start no other heavy work (P0-O2 Work 3). The probe starts 150 idle processes of its own and ends them itself. The text says the line `running as: a standard user` must be in the file (a window started normally gives it, even on an administrator account; `docs/STATUS.md` 7.16 item 3), and that a `trigger: fires` line on either machine stops the build: tell the lead now (P0.9; stop rule 2).
- `## 4. Probe 3: autostart`: `Run { uv run python scripts/probes/autostart.py }` into `autostart.txt`. A refused registration is a result, never retried with more rights (`autostart.py` lines 21-23, its docstring). If the file ends with a `problem: the delete FAILED` line, remove the task `\SubmeterAutostartProbe` in Task Scheduler, as the probe says.
- `## 5. The platform check again`: `Run { uv run python scripts/platform_check.py }` into `platform-check.txt`; it must print `administrator or root: False`.
- `## 6. Personal PC only: the start-up time`: `Measure-Command { uv run submeter --help }` 20 times, through `Run`, into `startup-time.txt`, printing each time in milliseconds and then the median and the worst (P0-O2 Work 6; P0.14). The work PC skips it (P0-O2 Work: "Step 6's timing is not asked for from the work PC").
- `## 7. Defender after the probes`: the query of `step1-procedure.md` step 4, unchanged except that `$start` is read from `probes-start.txt` (so the step works after a window was closed), into `defender-asr.txt`. The text says, as P0-O1's Work 5 does, that an event naming python.exe stops the build for a ruling, and that if a standard user cannot read the log the error is the file's content and the owner rules how it is read (Q4).
- `## 8. The summary screen`, on both machines: `uv run python scripts/probes/owner_summary.py docs/review/ground-windows/probes`, run as it is, not through `Run` and not into a file. What the words mean (`pass`, `fail`, `fired` and `not fired`, `scheduled task` and `Run key`, `unavailable`), in the words of P0-W6a-T2's Provides; that `unavailable` means the step's file cannot say or the run is not evidence, and the step is run again; and that a reason holding `stops the build` means: stop, tell the lead now. On the personal PC the screen is a check before step 9; on the work PC it is the result.
- `### The work-PC ending`, after step 8 and before step 9: stop here; tell the lead the word on each line (the lead records them in `docs/STATUS.md` section 5, "Work PC results by word"); skip step 6 and step 9; make no branch, no commit and no push, and copy no file, figure or text off the machine; the files under `probes/` stay on the work PC. Then the restore lines, in one `powershell` block, each limited to `docs/review/ground-windows/probes`: `if (git ls-files docs/review/ground-windows/probes) { git restore -- docs/review/ground-windows/probes }` and `git clean -f -d -- docs/review/ground-windows/probes`, run only after every word is given to the lead, or at the start of a restart (step 0); they stage, commit and push nothing.
- `## 9. Personal PC only: read, replace the names, check, commit and push`: as `step1-procedure.md` step 12 and `docs/PLAN.md` 6.2 step 4's commit block, for this folder: `git switch -c owner/P0-O2`; `uv run python scripts/probes/replace_names.py docs/review/ground-windows/probes` (it must end `0 not scanned`); read every file (`autostart.txt`'s read-back XML especially, which holds the user name, P0-O2 Rules); `git add docs/review/ground-windows/probes`; `git grep --cached -n -i -F -e $env:USERNAME -e $env:COMPUTERNAME -- docs/review/ground-windows/probes`, which must print nothing; `git status --short`; `git commit -m "P0-O2: owner's evidence"`; `git push origin owner/P0-O2`.
- `## The files`: a table of every file the run saves, with its step and what to read in it, as `step1-procedure.md`'s table does.

Everywhere: a request to elevate, or a block by security software or policy (an attack surface reduction event, an AppLocker or Device Guard refusal, a quarantined file), on either machine, stops the run and the build: tell the lead and never work round it (P0-O1 Work 9; prompt section 1, stop rules 4 and 5). This is said in the opening rules and again in the work-PC ending.

**The files the procedure saves**, all under `docs/review/ground-windows/probes/`. The names marked * are fixed by `docs/tasks/P0-W6a-T2.md` (Uses), which the summary screen reads; `startup-time.txt` is fixed by `docs/tasks/P0-O2.md` (Provides); `probes-start.txt` is this procedure's own.

| File | Step |
| --- | --- |
| `checks/0-commit.txt`*, `checks/0-integrity.txt`* | 1 |
| `checks/1-sync.txt`*, `checks/2-ruff-check.txt`*, `checks/3-ruff-format.txt`*, `checks/4-mypy.txt`*, `checks/5-mypy-win32.txt`*, `checks/6-mypy-linux.txt`*, `checks/7-pytest.txt`*, `checks/8-marked.txt`* | 1 |
| `probes-start.txt` | 2 |
| `job-object-terminal.txt`*, `job-object-vscode.txt`*, `job-object-claude-code.txt`* | 2 |
| `bulk-snapshot.txt`* | 3 |
| `autostart.txt`* | 4 |
| `platform-check.txt`* | 5 |
| `startup-time.txt` | 6 (personal PC only) |
| `defender-asr.txt`* | 7 |

Later readers: the owner in P0-O2 on both machines; P0-W6a-T2's screen, through the files; the code reviewer of `owner/P0-O2` and the gate reviewer, through the files the personal PC pushes.

## Work

1. **Tests first**, as under Tests first, in `tests/test_probe_procedure.py` only; push them alone (prompt 3.4 step 4).
2. **The procedure**, as under Provides, in that order of headings. Copy `Run`, the UTF-8 lines of the setup block and the Defender query from `step1-procedure.md` rather than writing them again, so that the two procedures write files of the same form.
3. **Nothing from P0-W6a-T2's branch.** The procedure names the screen's command line and the file names as P0-W6a-T2's card gives them; the tests hold those names as constants copied from that card, with a comment naming it, and import nothing from `scripts/probes/owner_summary.py`. If the builder finds P0-W6a-T2's card and this one disagree on a name, it reports it under "Questions for the lead" and does not choose.
4. **docs/14**: none expected (`docs/14-baseline-modules.md` describes modules under `src/` and the test files; builder's choice to propose a line for `tests/test_probe_procedure.py`, named in the report).

Builder's choice, named in the report: the prose between the blocks; the exact text of the Claude Code PowerShell one-liner and of the start-up timing block; how step 7 reads `probes-start.txt`.

## Tests first

All in `tests/test_probe_procedure.py`. They read `docs/review/ground-windows/probes-procedure.md` as UTF-8 text, `docs/PLAN.md` for 6.2 step 4's `Save` block, and nothing else; helpers like `fenced_blocks` and `heading` of `tests/test_probe_owner_summary.py` are written again in this file (that file is P0-W6a-T2's in this wave). The file names and the summary command are constants copied from `docs/tasks/P0-W6a-T2.md`. Every test runs on both systems; each fails at B because the procedure does not exist (`FileNotFoundError`).

| Test | Asserts | Fails at B because |
| --- | --- | --- |
| `tests/test_probe_procedure.py::test_the_procedure_saves_each_file_the_screen_reads` | For each file marked * under Provides, and for `startup-time.txt` and `probes-start.txt`, a line inside a `powershell` block holds `Out-File -Encoding utf8 "$d\<name>"` (with `checks\` before the check files' names); `job-object-claude-code.txt` also appears in the `bash` block as `docs/review/ground-windows/probes/job-object-claude-code.txt`; no other file name under `$d` is written | the procedure does not exist |
| `::test_the_check_run_uses_the_plans_commands` | Every `Save <name> { <command> }` line of `docs/PLAN.md` 6.2 step 4's block has a line in step 1 holding `Run { <command> }` and `"$d\checks\<name>.txt"`, with the same command text; the probe lines hold `uv run python scripts/probes/job_object.py terminal`, `vscode` and `claude-code`, `scripts/probes/bulk_snapshot.py`, `scripts/probes/autostart.py` and `scripts/platform_check.py` | the procedure does not exist |
| `::test_every_file_starts_with_its_command_and_ends_with_exit` | The one block that defines `function Run(` writes a line `"`$ $text"` and a line `"exit=$code"`; every `powershell` line that holds `Out-File` into `$d` starts with `Run {`, except the Claude Code one-liner, which itself writes a `$ ` line and `exit=`; the `bash` line echoes `'$ uv run python scripts/probes/job_object.py claude-code'` first and `"exit=$?"` last; no line outside a `bash` block matches `[^-]> *"?docs` (no bare `>` into the repository in PowerShell) | the procedure does not exist |
| `::test_both_machines_end_on_the_summary_screen` | `uv run python scripts/probes/owner_summary.py docs/review/ground-windows/probes` appears in a `powershell` block under the `## 8.` heading and nowhere through `Run` or `Out-File`; the `## 8.` heading comes before `### The work-PC ending`, which comes before the `## 9.` heading; the step-8 text holds `stops the build` and `tell the lead now` | the procedure does not exist |
| `::test_the_work_pc_path_commits_nothing` | Every line holding `git add`, `git commit`, `git push` or `git switch -c` comes after the `## 9.` heading, which holds `personal pc only` (any case), as does the `## 6.` heading; every `git restore` or `git clean` line lies inside a fenced block between `### The work-PC ending` and `## 9.`, names `docs/review/ground-windows/probes` and no other folder, and the `git restore` line starts with `if (git ls-files docs/review/ground-windows/probes) {`; step 0's text holds `restore lines`; the work-PC ending's text holds `no branch`, `no commit` and `no push` | the procedure does not exist |
| `::test_the_personal_pc_replaces_names_and_checks_before_the_commit` | Inside step 9, in this order: `git switch -c owner/P0-O2`, `scripts/probes/replace_names.py docs/review/ground-windows/probes`, `git add docs/review/ground-windows/probes`, `git grep --cached -n -i -F -e $env:USERNAME -e $env:COMPUTERNAME -- docs/review/ground-windows/probes`, a `git commit` line, `git push origin owner/P0-O2` | the procedure does not exist |
| `::test_nothing_runs_elevated_and_a_block_stops_the_run` | The opening holds `Run as administrator` in a sentence that says not to use it; step 2's text, between the `## 2.` and `## 3.` headings, names `VS Code` and `Claude Code` and holds `started normally` and `administrator` (any case), so that it says both are started normally, never as administrator; the text holds `request to elevate` and `security software` both before step 1's heading and in the work-PC ending; no line of any fenced block holds `RunAs`, `-Verb`, `sudo` or `Start-Process` (any case) | the procedure does not exist |

The first commit after B changes `tests/test_probe_procedure.py` and nothing else (prompt 3.4 step 4). Its CI run must show what `docs/PLAN.md` 7.2 step 1 expects: mypy errors, if any, only in that file; the failed or errored tests exactly the seven above, on both runners; every other test passed.

A task that delivers a document and its tests names the fault the reviewer plants (`docs/PLAN.md` 7.2 step 4): in a scratch copy at the tip, (a) remove the line `"exit=$code"` from `Run`, and `test_every_file_starts_with_its_command_and_ends_with_exit` fails; (b) move the `git commit` line above the `## 9.` heading, and `test_the_work_pc_path_commits_nothing` fails; (c) change `bulk-snapshot.txt` to `bulk.txt` in step 3, and `test_the_procedure_saves_each_file_the_screen_reads` fails. The builder runs all three and puts the outputs in the report.

## Acceptance

Run in the builder's working copy at the branch tip.

1. `uv run pytest tests/test_probe_procedure.py -q -rfE` → `7 passed`.
2. The seven checks of `AGENTS.md`, each exit 0, with the system named. The CI run of the last change commit passes in checks-windows and checks-linux.
3. Ownership: `git diff --name-only <B>..HEAD` → only `docs/review/ground-windows/probes-procedure.md` and `tests/test_probe_procedure.py`.
4. Tests first: `git diff --name-only <B> <test-only commit>` → only `tests/test_probe_procedure.py`; its CI run as under Tests first.
5. The planted faults (a), (b) and (c) of Tests first: each gives `1 failed` for its named test; the report holds the three outputs.
6. `grep -n -E 'git (add|commit|push|switch -c)' docs/review/ground-windows/probes-procedure.md` → every line number greater than that of `grep -n '^## 9\.' docs/review/ground-windows/probes-procedure.md`, whose text names the personal PC.
7. `grep -n -i -E 'runas|-verb|sudo|start-process' docs/review/ground-windows/probes-procedure.md` → prints nothing.
8. Line endings: `git ls-files --eol docs/review/ground-windows/probes-procedure.md tests/test_probe_procedure.py` → `i/lf` for each.

## Gate evidence

P0.2 (b), P0.3, P0.8, P0.9, P0.10 and P0.14 (`docs/PLAN.md` 6.4), through the files the owner saves by this procedure on the personal PC (the evidence) and the words the work PC's screen shows (6.2 step 4). P0.12 reads the B1, B2 and B3 files it saves.

## Rules that bear on this task

- Fixed rule 1 (observe only): the procedure runs the probes as merged; it adds no command that changes a process or a setting. The only things it removes are its own output on the work PC (the restore lines) and, if the probe could not, the probe's own scheduled task.
- Fixed rule 2 (no administrator rights): every block runs in a PowerShell window started normally, and VS Code and Claude Code, whose terminals run probe 1, are started normally too (step 2; an elevated one would give probe 1 a `pass` that is not evidence, and nothing on the screen would show it); `0-integrity.txt` and `platform-check.txt` show it; no line elevates (Acceptance 7); a request to elevate stops the run.
- Fixed rule 3 (nothing leaves the machine): only step 9 on the personal PC pushes, to `origin`, after the names are replaced and checked; the work PC has no branch, commit or push, and nothing is copied off it (`docs/STATUS.md` 7.10).
- `AGENTS.md`, anonymisation: names are replaced and the name check prints nothing before the commit (`docs/PLAN.md` 6.2 step 4); the tests use no real name.
- Prompt section 1, stop rules 2 to 5: a probe 2 trigger that fires, probe 1's step a or b failing, an event naming python.exe, a request to elevate or a block by security software, on either machine, stops the build; the procedure says so where each can happen.
- B16: nothing is installed for probe 1's step f.
- `docs/PLAN.md` 4.1 rule 1: nothing under the owner's folder `probes/` is owned or created by this task.
- `docs/PLAN.md` 4.1 rule 5: this card, `docs/tasks/P0-O2.md`, `docs/tasks/P0-W6a-T2.md` and `docs/PLAN.md` are the lead's; the builder changes none of them.

## Questions for the lead

New with this card; numbered after CQ-32 of `docs/tasks/P0-W6a-T2.md`. The card is written for each default.

- `CQ-33`: whether the work PC also runs probe 1 from Claude Code's shell when Claude Code there has no Git for Windows and runs commands through its PowerShell tool. Default: yes, with the PowerShell one-liner of step 2; P0-O2's Work says Claude Code is installed on the work PC and probe 1 runs from its shell there too (`docs/STATUS.md` 7.12). If the answer is "the bash form only", the PowerShell one-liner and its part of `test_every_file_starts_with_its_command_and_ends_with_exit` go.
- `CQ-34`: the extra file `probes-start.txt`, which P0-O2's card does not list, holding the time the Defender query of step 7 searches from. Default: saved, as `step1-procedure.md` saves `platform-check-start.txt`, so that step 7 still works after a window was closed during probe 2's 80 minutes; P0-O2's Acceptance 5 asks for the files it lists and forbids no other. If the answer is "no extra file", step 7 keeps `$start` in the window only and says not to close it.

## Review notes

### Round 1

- Reviewer agent id: afcd148136c5233f4
- Date: 2026-12-02 17:34
- Verdict: PASS
- Reply (word for word):

> PASS
>
> P0-W6a-T3 passes all six checks with no defects. Checked on Linux 7.0.0-43-generic in my own worktree, detached at aafa306 (the branch tip). Nothing was committed or pushed. I planted the three faults the card names, one at a time, and restored the file after each; `git status --short` is now empty.
>
> 1. **Ownership: pass.** `git diff --name-only 6e94aec origin/task/P0-W6a-T3` prints only `docs/review/ground-windows/probes-procedure.md` and `tests/test_probe_procedure.py`, the two paths on the card's Owns line. B is an ancestor of the tip. Nothing is created under `docs/review/ground-windows/probes/`.
>
> 2. **Tests first: pass.**
>    - `git diff --name-only 6e94aec c7bb24c` prints only `tests/test_probe_procedure.py`. The later commit 6b0cc57 adds only the procedure (263 lines), so the tests did not change after the test-only commit.
>    - CI run 46984868258 (of c7bb24c, failure as expected):
>      - checks-linux: ruff check, ruff format and all three mypy steps passed ("Success: no issues found in 59 source files", so no mypy errors). Pytest "7 failed, 295 passed, 4 skipped".
>      - checks-windows: same, with pytest "7 failed, 296 passed, 3 skipped".
>      - On both runners the FAILED lines are exactly the seven tests the card names, each a FileNotFoundError on the missing procedure.
>    - CI run 46985109166 (of 6b0cc57, the last change commit): checks-linux success, "302 passed, 4 skipped"; checks-windows success, "303 passed, 3 skipped".
>    - Planted faults (card, Tests first, `docs/PLAN.md` 7.2 step 4), each run with `uv run pytest tests/test_probe_procedure.py -q`:
>      - (a) `sed` deleted `  "exit=$code"` from `Run` (line 60): `test_every_file_starts_with_its_command_and_ends_with_exit` FAILED, "1 failed, 6 passed".
>      - (b) moved `git commit -m "P0-O2: owner's evidence"` from line 241 to above the `## 9.` heading: `test_the_work_pc_path_commits_nothing` FAILED. `test_the_personal_pc_replaces_names_and_checks_before_the_commit` also fails, because the commit line has left step 9: "2 failed, 5 passed".
>      - (c) `bulk-snapshot.txt` changed to `bulk.txt` on line 126: `test_the_procedure_saves_each_file_the_screen_reads` FAILED. `test_the_check_run_uses_the_plans_commands` also fails: "2 failed, 5 passed".
>    - In every case the named test fails. Card Acceptance 5's "1 failed" holds when only the named test is run, as the builder did with `-k`. I record the extra failures as expected side effects, not defects.
>
> 3. **Acceptance: pass.**
>    - 1: `uv run pytest tests/test_probe_procedure.py -q -rfE` gives "7 passed in 0.16s".
>    - 2: the seven checks at the tip on Linux:
>      - `uv sync`: ok
>      - `ruff check`: "All checks passed!"
>      - `ruff format --check`: "189 files already formatted"
>      - mypy, mypy `--platform win32`, mypy `--platform linux`: each "Success: no issues found in 59 source files"
>      - `pytest`: "302 passed, 4 skipped"
>      - CI 46985109166 passed in checks-windows and checks-linux.
>    - 3 and 4: see checks 1 and 2.
>    - 5: see check 2.
>    - 6: `grep -n -E 'git (add|commit|push|switch -c)'` gives lines 220, 231, 241 and 242. `grep -n '^## 9\.'` gives line 215, "## 9. Personal PC only: read, replace the names, check, commit and push". Every git line comes after it.
>    - 7: `grep -n -i -E 'runas|-verb|sudo|start-process'` prints nothing.
>    - 8: `git ls-files --eol` shows `i/lf w/lf` for both files.
>    - I also read the procedure against the card's Provides heading by heading, against `docs/PLAN.md` 6.2 step 4 (`Save` lines 2108-2117 and the commit block) and against `docs/tasks/P0-W6a-T2.md` (Uses, Provides):
>      - The ten check commands and names match the plan's `Save` block.
>      - `Run` and the Defender query are copied unchanged from `step1-procedure.md` (lines 52-69 and 114-125).
>      - The bash line for Claude Code is the card's text, word for word.
>      - The file names and the summary command match P0-W6a-T2's card.
>      - The strings the procedure quotes exist in the probes: "running as: a standard user", "trigger: fires", "the delete FAILED", `\SubmeterAutostartProbe`, "administrator or root:", and "not scanned" in replace_names' last line.
>
> 4. **Rules: pass.**
>    - No `pyproject.toml` or `uv.lock` change (the diff has only the two owned paths).
>    - Fixed rule 1 (observe only): the only things removed are the procedure's own output (restore lines limited to the probes folder) and, if the probe could not delete it, the probe's own task.
>    - Fixed rule 2 (no administrator rights): nothing elevates (Acceptance 7). A window started normally is required, and so are VS Code and Claude Code. A request to elevate or a block by security software stops the run, which the opening (line 19) and the work-PC ending (line 206) both say.
>    - Fixed rule 3 (nothing leaves the machine): the only push is in step 9, on the personal PC, after `replace_names` and the `git grep --cached` name check.
>    - The tests hold no real names and import nothing from `scripts/`. This is not a gate harness.
>
> 5. **Line endings and size: pass.** Both files are new, ASCII and LF, so no file shows every line changed without a content change. The diff is 575 added lines (263 + 312): under 600, and under the card's own 850-line allowance for this branch.
>
> 6. **Report: pass.** `git log -1 --format=%B origin/task/P0-W6a-T3` (aafa306) has every heading of the report format in section 3.4.1, in order: Report, Base commit/Branch/Working copy, Round, Test-only commit, Change commits, Checks, CI, Files changed, docs/14, Change requests, Questions for the lead, Timings, Processes stopped. The builder added "Acceptance" and "Builder's choices" between Files changed and docs/14. The docs/14 entry proposes a new bullet for `tests/test_probe_procedure.py`, after the `tests/test_probe_bulk.py` bullet (`docs/14-baseline-modules.md` line 475), and it describes the seven tests accurately. CQ-33 and CQ-34 were built at their defaults (the PowerShell one-liner for Claude Code is present; `probes-start.txt` is saved).
>
> Files reviewed:
> - /code/submeter-pc-monitor/submeter-pc-monitor-extract/.claude/worktrees/agent-afcd148136c5233f4/docs/review/ground-windows/probes-procedure.md
> - /code/submeter-pc-monitor/submeter-pc-monitor-extract/.claude/worktrees/agent-afcd148136c5233f4/tests/test_probe_procedure.py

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
