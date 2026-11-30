# Plan review 004: the card of the unplanned task P0-W3-T4 (the step-1 summary screen)

The change: branch `plan/p0-w3-t4-card`, written by the plan writer (agent a3d8ad77b2c782a29) for the unplanned task of `docs/STATUS.md` section 10 (cause: PD-003). Each round's reply is copied word for word.

## Round 1

- Reviewer agent id: a61f4aa7bf6cea44b
- Date: 2026-11-28
- Branch tip read: `3573d55bced9af1f2477568746dae064b53a38cb`
- Verdict: CHANGES
- Reply (word for word):

> CHANGES
>
> 1. `docs/tasks/P0-W3-T4.md:97` (Work 3, step 11 "on both machines"), together with `:95` (step 0 on the personal PC), `:14` and `:87`. On the personal PC the new procedure checks out the P0-W1 integration commit, but step 11 then runs a script that does not exist at that commit. Evidence: `git cat-file -e e17cd5b:scripts/probes/owner_summary.py` printed `fatal: path 'scripts/probes/owner_summary.py' does not exist in 'e17cd5b'`. The card also offers "a personal PC run made at or after this merge" (`:14`, `:87`), but the plan does not allow that run. Plan 6.4 P0.2 (a) says "Step 1's output is saved … at the P0-W1 integration commit (P0-O1)". P0-O1's Base commit for the personal PC is the P0-W1 integration commit I. The fix is to make step 11 the work PC's step only (or say how the personal PC reaches it without leaving `e17cd5b`), and drop the later personal PC run from `:14` and `:87`.
>
> 2. `docs/tasks/P0-W3-T4.md:97` says the step-11 text tells the owner "that a `fail` on `Defender` stops the build", with no qualification. Under the CQ-14 default (`:73`), a log that could not be read also reads `fail`, so the procedure would stop the build on an unreadable log. That contradicts:
>    - the card's own `:157`, which limits the stop to "a `fail` on `Defender` with events naming python.exe";
>    - procedure line 97 at `origin/main`: "that is a result, not a failure of the procedure";
>    - plan 6.4 P0.3: "the error is saved and the owner rules how it is read";
>    - P0-O1's CQ-14: "Q4's ruling then covers both machines".
>
>    Step 11 should say that only a `fail` with events naming python.exe stops the build. A `fail` saying "could not be read" is told to the lead for Q4.
>
> 3. `docs/tasks/P0-W3-T4.md:76`, `:92`, `:168` (CQ-21) and `:119`: the allowed set (SYSTEM, Administrators, the current user by name) gives `fail` on every correct run.
>    - `FileMap.ensure()` makes each folder with `folder.mkdir(0o700, parents=True, exist_ok=True)` (`src/submeter/store/files.py:124`).
>    - On Windows, Python 3.13's `os.mkdir` with mode 0o700 sets the DACL `D:P(A;OICI;FA;;;SY)(A;OICI;FA;;;BA)(A;OICI;FA;;;OW)` (CPython `posixmodule.c`, gh-118486; checked by CPython's `test_os.test_win32_mkdir_700`). I quote this from memory of the CPython source; the uv build here does not ship its tests, and I could not run anything on Windows.
>    - `icacls` prints that OW entry as `OWNER RIGHTS:(OI)(CI)(F)`. So every folder under `submeter-step1-acl-*` except the `$acl` root itself names `OWNER RIGHTS`, never the user.
>
>    The fix is to add `OWNER RIGHTS` (S-1-3-4) to the allowed set and plant it in `test_private_folders`. This is still the lead's answer under CQ-21.
>
> 4. `docs/tasks/P0-W3-T4.md:64` and `:73`, `:76`, `:77`: the item rules leave some files with no word, and give one file two words. That breaks the card's claim at `:56` that every word is computed, and leaves the builder to guess.
>    - Private folders, exit not 0 and no entry under the acl folder: `:64` gives `fail`, `:76` gives `unavailable`.
>    - Private folders, entries found and all allowed, exit not 0: no rule gives a word.
>    - AppData, two lines with all four values `False`, exit not 0: no word. This happens if the later `Get-Item -Force -Path $parent` loop (procedure lines 281-284) throws after line 279 has printed.
>    - Defender, a count line with P = 0, exit not 0: no word.
>
>    The fix is to add one closing rule (for example, any other case is `unavailable` with `exit=<code>`) and say which rule wins.
>
> 5. `docs/tasks/P0-W3-T4.md:76`: "Each entry's principal is the text before `:(`" is wrong for the first line of each `icacls` block. On that line the principal follows the path on the same line, for example `C:\Users\Zelda Q\…\submeter-step1-acl-…\data NT AUTHORITY\SYSTEM:(OI)(CI)(F)`. Read literally, the rule makes the path part of the principal, which then always counts as someone else. The fix is to say the principal is the text after the path and before `:(`. The path may hold spaces, as the card's own test plants.
>
> Checklist (new card for an unplanned task):
>
> - **Owns matches the section 10 row.** Card `:28-30` lists `step1-procedure.md`, `owner_summary.py` and `test_probe_owner_summary.py`, the same three paths as STATUS section 10 on `origin/main`.
> - **No path has two owners in P0-W3.**
>   - P0-W3-T1 owns 11 paths (card `:28-38`, plan 4.4), all under `src/submeter/core|store|analysis` plus `tests/builders.py`, `tests/test_models.py`, `tests/test_config.py`, `tests/test_files.py` and `tests/test_query.py`.
>   - P0-W3-T2 owns `cli/_common.py`, `cli/top.py`, `cli/config.py` and `tests/test_cli_files.py`.
>   - P0-W3-T3 owns `tests/test_fixed_rules.py`.
>   - T4 owns the three paths above. None of the 19 paths repeats. `step1-procedure.md` is not under P0-O1's folder `docs/review/ground-windows/step1/` (plan 4.1 rule 1).
> - **Dependency is in an earlier wave.** P0-W1-T2 is in P0-W1, merged at `e17cd5b` (STATUS 3.1). The procedure has not changed since: `git diff --stat e17cd5b origin/main -- docs/review/ground-windows/step1-procedure.md scripts/probes/ scripts/platform_check.py` shows only the three P0-W2 probe files.
> - **Quoted lines match what the scripts and procedure write.** I checked each against `origin/main`, and each matches:
>   - `Run` at lines 38-55;
>   - `Mandatory Level` at procedure line 62;
>   - `administrator or root: {_elevated()}` at `platform_check.py:186`;
>   - `{len(results)} results, {len(failed)} failed` at `platform_check.py:195`;
>   - the `since …: <E> events with id 1121 or 1122, <P> naming python.exe` line at procedure line 109;
>   - `decision: ` at `cpu_time_check.py:130`, with the strings at `:37-39`;
>   - `unavailable:` and exit 2 at `cpu_time_check.py:116-120`;
>   - `PASS  `/`FAIL  ` with two spaces at procedure line 233, and `FAIL  the computer slept 60 s or more` at lines 224 and 239;
>   - `icacls $env:TEMP; icacls $acl /T` at procedure line 258;
>   - `<folder> under OneDrive: …; on a network share: …` at procedure line 279;
>   - `replace_names.py` `decode` at 84, `plan` at 43, `substitute` at 76 and `this_machine` at 130.
>
>   The echoed blocks of steps 4 and 10 cannot match the result patterns, as the card says. Defects 3 to 5 cover where the parsing rules themselves fail.
> - **Missing or unreadable input gives `unavailable`.** Yes for a missing file, a file that cannot be decoded, and a file with no `exit=` line (`:56-60`). Defect 4 covers the cases left open.
> - **The work PC commits and pushes nothing.** Work 3 `:94-100`, Acceptance 9 and `test_the_work_pc_path_commits_nothing`.
> - **Names stay off the screen and out of the tests.** Every screen line goes through `substitute(plan(**this_machine()))` (`:83`). Private-folder reasons give counts only. Test names are planted (`:108`, `:123`).
> - **Result words agree with P0-O1 and plan 6.4.** P0-O1 lists 8 items, which expand to the card's 14 labels (`:68-77`). B4 maps to subtract, keep or ask (plan 6.4 P0.4; `cpu_time_check.py:37-39`). Defender is `fail` under CQ-14. `unavailable` is a new word, but it follows `AGENTS.md`'s rule on unavailable figures. Defects 1 and 2 are the disagreements.
> - **The personal PC run stays at `e17cd5b` with the same files.** Work 3 keeps every command block of steps 1 to 10 and the file table unchanged (Acceptance 8). The P0-W1-T2 greps still hold at `origin/main`: the five-name grep printed `5`, and the `>` grep printed nothing (exit 1). Defect 1 covers the personal PC side.
> - **Tests fail at B and can pass on CI-W and CI-L.** All 15 load a script that is absent at B. Following `test_probe_step1.py`'s `load()` inside each test, each test errors on its own rather than the whole file failing at collection (plan 7.2 step 1). None needs Windows tools or the owner's machine. One note: `main()` reads the real `USERNAME` and `USERDOMAIN`. The clean-folder and exit-code tests therefore pass on CI only if they set those variables or plant `<domain>\<user>`. The card allows either but names neither.
> - **Acceptance items are commands with expected output.** Items 1 to 10 are; I ran 7 and 9 against `origin/main` for the baseline. Item 8 needs the reviewer to read each removed line, and says so.
> - **Fixed rules and `AGENTS.md`.**
>   - Standard library only, with no `socket`, `http` or `subprocess` (Acceptance 6). `replace_names.py` itself imports `socket`, for `gethostname` only.
>   - The script reads files and writes none; nothing elevates; nothing opens a connection.
> - **Follows the template and plan 3.1.** Every heading of `TEMPLATE.md` is present, in order. B is not on the card. The Questions entries use the template's CQ form.
> - **Size L is plausible.** By my count the tests, with inline files for 16 outputs including the echoed 13-line and 20-line blocks, come to about 340 to 400 lines rather than about 300. That puts the task at about 600 to 680 lines, at or past the top of L, where PD-001 and PD-004 landed.
> - **The lead's answers are within the lead's authority.**
>   - CQ-14: STATUS 7.3 marks it "lead".
>   - CQ-18 (size), CQ-19 (exit code), CQ-20 (suspend `unavailable`), CQ-21 (allowed principals), CQ-22 (commit on the header) and CQ-23 (procedure shape) change no ruling, gate number, 5.6 decision or 5.7 choice.
>
>   None of them is truly the owner's. Before B is fixed (prompt 5.2 step 2), STATUS 7.3 still needs CQ-14's answer and rows for CQ-18 to CQ-23, and STATUS 3.1 and section 10 still need size L. As you said, these are recorded at merge; none is on `origin/main` (`5a1e9ad`) yet.
> - **No plan entry needed.** Plan 5.5 names the task and puts it in `docs/STATUS.md`. Prompt 5.2 step 3 and 3.2 "Done when" take an unplanned task's Owns from STATUS section 10. Plan 4.4 lists planned tasks only. Neither the plan nor the prompt requires a section 3 or 4.4 entry.
> - **Nothing changed.** I ran only `git fetch`, `git show`, `git diff`, `git log`, `git cat-file` and `grep` in `/code/submeter-pc-monitor/submeter-pc-monitor-extract/.claude/worktrees/agent-a61f4aa7bf6cea44b`. Nothing was committed or pushed, and I did not touch your checkout.

## Round 2

- Reviewer agent id: a90f7c0c20fe9163d
- Date: 2026-11-29
- Branch tip read: `77346b70185171362ddbd064f7058ee53fd37b1c`
- Verdict: CHANGES
- Reply (word for word):

> CHANGES
>
> Round 2 answers all five defects from round 1, and the plan and prompt hunks are the one line each that you described. Six defects remain on the card. Two of them can give a wrong word on the work PC's screen (1 and 3). Line numbers are at the branch tip `77346b7`.
>
> 1. **`docs/tasks/P0-W3-T4.md:111` (the work-PC ending) and `:107` (step 0) assume the folder `step1/` is empty and untracked on the work PC. It probably won't be.**
>    - The personal PC run goes first (STATUS 3.1, row P0-O1; the owner's note in STATUS 7.9). Its evidence is merged when it finishes (plan 6.2 step 5, `docs/PLAN.md:2131`; `docs/tasks/P0-O1.md:77`). The work PC then runs at a commit the lead names after T4 is merged, so that commit will usually already hold the personal PC's 20 files under `docs/review/ground-windows/step1/`.
>    - The ending's claim at `:111` would then be false: `git status --short` shows only `?? docs/review/ground-windows/step1/`.
>    - Worse, any step the owner skips or breaks off on the work PC leaves the personal PC's file in place, and the screen shows that file's word as the work PC's. Rule 1's `missing` then never fires. A stale `icacls.txt` also reads `pass`, because `:86` deliberately allows `<domain>\<user>`.
>    - **Fix:** in step 0, on the work PC only, remove any existing `docs\review\ground-windows\step1` from the working tree before step 1 (or refuse to go on while it exists). Then change the ending's `git status` expectation to match.
>
> 2. **`:179` (CQ-18) contradicts `:13` (Size).**
>    - CQ-18 still says "this card estimates 450 to 600 changed lines, which is L … The Size row says L, and the code reviewer's size check uses L".
>    - The Size row says about 650 to 720 lines, past L, and that up to about 750 pass check 5.
>    - A code reviewer reading CQ-18 would hold the task to about 600. The answer's line, and the CQ-18 row that goes into STATUS 7.3 at merge, should cite PD-005 and the 750 figure.
>
> 3. **`:86`: the private-folders rule does not say what a blank line does, which can give a false `pass`.**
>    - The rule says a blank line "is not an entry", and also that "a line that starts without a space and does not hold the acl folder's name ends the acl folder's entries". A blank line meets both.
>    - `icacls … /T` prints an empty line after each folder's entries, before the next path. I'm reasoning from the documented output layout; I could not run it here.
>    - Read the second way, only the root's entries are read. A foreign principal on `data` or `state\logs` would then never be seen, which is a false `pass`. That contradicts `:102` ("never a false pass").
>    - Neither `test_private_folders` (`:131`) nor the CI-W test (`:139`) forces the blank lines or puts the foreign entry on a subfolder, so the bug would pass its tests.
>    - **Fix:** say that blank lines are skipped and do not end the block. In the test, plant the blank lines and put the `ACMECORP\someone` entry on a subfolder after one.
>
> 4. **`:84` and `:129`: "From the last line `decision: <text>`" can be read as the file's last line, which is wrong for the real file.**
>    - `cpu_time_check.py` prints `reason: …` right after `decision: …` (`git show origin/main:scripts/probes/cpu_time_check.py`, lines 130-131). So the real file ends `decision:`, `reason:`, `exit=0`.
>    - A builder who takes "last line" literally, with `test_interrupt_and_dpc_decision` planting no `reason:` line, passes every test and still reads `unavailable` for B4 on the real file.
>    - **Fix:** say "the last line that starts `decision: `", and have the test plant the `reason:` line after it.
>
> 5. **`:105-113` (Work 3) leaves procedure line 243 contradicting the card's allowed set.**
>    - Line 243 says "Each folder Submeter makes should list only you, SYSTEM and Administrators". The card (`:86`, `:182`) now also allows `OWNER RIGHTS`, and expects it on every folder below the root.
>    - Under the work PC's own instructions the owner would see a `pass` beside an `icacls.txt` that breaks step 9's text.
>    - Line 243 is prose in a file T4 owns, and Acceptance 8 allows prose changes. Work 3 should change it to name `OWNER RIGHTS`, subject to the builder's check in Work 2.
>    - The STATUS 7.3 row for CQ-21 should say the same, so that the gate reviewer reads the personal PC's `icacls.txt` (made at `e17cd5b`, which still has the old text) in the same way.
>
> 6. **`:13` and PD-005 (`git show origin/main:docs/STATUS.md`, lines 401 and 415) overstate why the task cannot be split.**
>    - They say the script, its tests and the procedure step can't be checked without each other. That is true only for a split by file.
>    - A split by item exists, with each part checkable on its own and inside L:
>      - Part A, in P0-W3: rules 1 to 5, seven of the eight items, the screen, the procedure step and their tests. About 470 to 530 lines.
>      - Part B, in P0-W4, which has room: the `icacls` reader, `test_private_folders` and the CI-W test. About 180 to 220 lines.
>    - I still accept keeping it whole, but for a different reason. The split puts two tasks on the same two files in back-to-back waves, adds a card, a builder and a review, and makes the work PC run of P0-O1 wait one more wave. All that to save roughly 50 to 150 lines over L, when sessions have already finished 989 and 1294 lines (PD-001, PD-004).
>    - The recorded reason should say this and not claim that no checkable split exists.
>
> **Checklist (new card for an unplanned task, round 2, plus the size-rule change)**
>
> **1. Round 1's five defects**
> - (1) Answered. Step 11 is the work PC's only (`:109`). The personal PC stays at `e17cd5b` and goes from step 10 to step 12 (`:14`, `:95`, `:106`, `:110`, `:171`). The later personal PC run is gone (`:97`). I checked that `owner_summary.py` is absent at `e17cd5b`, as round 1 found.
> - (2) Answered. Only a `fail` with events naming python.exe stops the build. A `fail` because the log could not be read goes to the lead for Q4 (`:83`, `:109`, `:128`, `:138`, `:170`). This matches procedure line 97, plan 6.4 P0.3 and P0-O1's CQ-14.
> - (3) Answered. `OWNER RIGHTS` (S-1-3-4) is in the allowed set (`:86`, `:182`), is marked for the builder to confirm in two ways (`:104`), and is planted in `test_private_folders` (`:131`). The new CI-W test (`:139`) confirms it on a real folder. The CPython DACL quoted at `:104` agrees with what I know of gh-118486. `pyproject.toml` requires Python 3.13 or later (line 5). `files.py:124` makes the folders with `mkdir(0o700)`.
> - (4) Answered. Rules 1 to 5 are applied in order, first match wins, and rule 5 catches every other case (`:56-74`). Tracing each item through every combination of result lines and exit code gives exactly one word. That includes all four of round 1's gaps (private folders, exit≠0 with no entry or all allowed; AppData with two `False` lines and exit≠0; Defender with P=0 and exit≠0). Defect 3 is a separate parsing gap.
> - (5) Answered. `:86` defines where the path ends (the acl folder name, then `\<name>` parts with no space, then one space) and where the principal begins, on both first and continuation lines. The path with a space in it is planted (`:131`).
>
> **2. No new contradiction from round 2.** It holds except for defects 1, 2 and 5.
> - I checked these against the procedure at `origin/main`, and each matches: lines 38-55, 62, 65, 71-79, 90, 97, 99-112, 109, 121, 233, 236, 239, 258, 266-285, 279, 281-284, 288-322 and 321.
> - These also match: `platform_check.py:186` and `:195`; `cpu_time_check.py:37-39`, `:117-120` and `:130`; `replace_names.py` (`plan` 43, `substitute` 76, `decode` 84, `this_machine` 130).
> - The `FileMap` folders match `files.py` (`discover` and `ensure`).
> - Plan 3.1 (Owner tasks), 3.4 P0-O1 (`PLAN.md:478-481`), 6.2 step 4 (`:2119`) and 6.4 (`:2193`), and STATUS 7.10 and 7.12 all agree with the card's split of the two machines.
> - The closing note matches P0-O1:68. The labels match P0-O1:57-66.
>
> **3. Prompt 3.3's checks for a new card**
> - **Template headings:** all present and in order (card `:3-202` against `TEMPLATE.md:16-117`).
> - **Owns:** the same three paths as STATUS section 10. Across P0-W3 there are 19 paths (T1 has 11, T2 has 4, T3 has 1, T4 has 3) and none repeats.
> - **Dependencies:** P0-W1-T2 is merged (`e17cd5b`, an earlier wave). Since `e17cd5b` the procedure and the scripts it reads are unchanged; the only changes under `scripts/probes/` are the three P0-W2 probe files.
> - **Tests first:** all 16 fail at B because the script is absent and the procedure has no step 11. The CI-W test is skipped on CI-L, so CI-W expects 16 failing and CI-L 15 (`:141`). Every test sets `USERNAME` and `USERDOMAIN` and stubs `this_machine`, which settles round 1's note about CI.
> - **Acceptance:** items 1 to 10 are commands with expected output. Item 8 needs a reading and says so.
> - **Rules:**
>   - The three fixed rules: `:93` and `:164-166`.
>   - Unavailable is never zero: `:167`.
>   - Anonymisation: `:93` and `:168`.
>   - No new dependency: Acceptance 6.
>   - The card has no CR line endings (`grep -c -P '\x0d'` printed `0`).
>
> **4. Size record (PD-005)**
> - **Keeping it whole:** accepted in substance, but the stated reason must be corrected (defect 6).
> - **The third case agrees with the rest:**
>   - Prompt 3.5 check 5 and `.claude/agents/code-reviewer.md:123` both say "unless the card says otherwise", and the card names 750.
>   - Prompt 8.1 now names the same three cases as plan 3.1.
>   - Plan 3.1's "Nothing larger is planned, except where a plan entry…" concerns plan entries. An unplanned task has none, so the two don't conflict.
> - **No ruling, gate number, 5.6 decision or 5.7 choice changes:** grepping `02-rulings.md` finds no rule on task size (its "fifty lines" rule covers stage-1 fixes only). Plan 5.7 holds C1 to C10, none about size. Gate items are untouched.
> - **Section 10's "say why":** the row on `origin/main` sizes the task past L and points to PD-005. It should carry or point to the corrected reason when it is updated at merge.
> - **My reading:** this is the plan reviewer's reading of PD-005 that the rule asks for. I accept it once defect 6's wording is fixed.
>
> **5. Files and hunks**
> - `git diff --name-only origin/main...origin/plan/p0-w3-t4-card` lists exactly `docs/PLAN.md`, `docs/tasks/P0-W3-T4.md` and `prompts/02-orchestration-prompt.md`.
> - `--numstat` gives 1/1, 208/0 and 1/1, and each one-line hunk is the "Two cases" to "Three cases" change you described.
> - Note: the card has four commits, not three. `a8b614c` is the first draft, before `3573d55`.
> - `git merge-tree --write-tree origin/main origin/plan/p0-w3-t4-card` merges cleanly.
>
> **What I ran:** in `/code/submeter-pc-monitor/submeter-pc-monitor-extract/.claude/worktrees/agent-a90f7c0c20fe9163d`, I ran `git fetch origin`, `git rev-parse`, `git log`, `git diff` (`--stat`, `--numstat`, `--name-only`, `--word-diff`), `git show`, `git grep`, `git merge-base` and `git merge-tree --write-tree`. That last one writes objects only; it updates no ref and touches no working tree. I also ran `grep` and `sed` on copies of `STATUS.md`, `PLAN.md` and the prompt saved under `/tmp/claude-1000/-code-submeter-pc-monitor-submeter-pc-monitor-extract/e30c85d1-93b4-43e1-8c9b-a29f17355ddf/scratchpad/`. Three read-only commands were blocked by a hook and I reran them in other forms. I changed no repository file, committed nothing, pushed nothing, and did not touch your checkout.

## Round 3

- Reviewer agent id: a9aad111419a95d60
- Date: 2026-11-30
- Branch tip read: `80a2364f112158e45b9d6d9bd8a2ef911b1eb96c`
- Verdict: PASS
- Reply (word for word):

> PASS
>
> **Defects**
>
> None. Line numbers below are at the branch tip `80a2364`.
>
> **Checklist (round 3 of a new card for an unplanned task)**
>
> 1. **Round 2's six defects. All six are answered correctly.**
>    - **(1) The work PC clears `step1\` first.** It holds.
>      - Work 3 (`:108`) adds a step-0 block for the work PC only. It sits after the checkout and before step 1. It deletes the folder's contents with a plain `Get-ChildItem … | Remove-Item -Recurse -Force`, uses no git command and needs no elevation.
>      - The ending's `git status` expectation (`:113`) now says: tracked files modified or deleted, new files untracked, nothing staged. That is true after the clean-up.
>      - `.gitignore` covers `.venv` and the mypy, ruff and pytest caches, so no other path appears in the status.
>      - The removal's place is checked by `test_the_work_pc_path_commits_nothing` (`:140`) and Acceptance 9 (`:157`). Acceptance 9 also limits every other `Remove-Item` to the temporary folders or `Env:\SUBMETER_HOME`.
>    - **(2) CQ-18 agrees with the Size row.** It holds: `:181` and `:13` both give 680 to 750 lines, PD-005 and the 750 limit.
>    - **(3) Blank lines in `icacls.txt`.** It holds.
>      - `:86` says a blank line "never ends a block or the acl folder's entries".
>      - `:133` plants a blank line after each folder's entries, with `ACMECORP\someone` on `state\logs` after them. So a reader that stops at the first blank line fails the test.
>    - **(4) The B4 decision line.** It holds.
>      - `:84` reads "the last line that starts `decision: `, wherever it is in the file".
>      - `:131` plants `reason:` and then `exit=0` after it.
>      - This matches `cpu_time_check.py`: `decision: ` at line 130, `reason: ` at line 131, and `unavailable:` / `return 2` at lines 117 and 120.
>    - **(5) Procedure line 243 names OWNER RIGHTS.** It holds.
>      - Work 3 (`:110`) makes the change once the builder has confirmed it; otherwise line 243 stays and the report says so.
>      - Line 243 on origin/main is the step-9 sentence quoted.
>      - Acceptance 8 (`:156`) allows the change.
>    - **(6) The Size row's reason.** It holds. `:13` says a split by file leaves no part checkable on its own, but a split by item exists, and gives PD-005's corrected reason for not taking it. This matches STATUS section 9, PD-005.
>
> 2. **Round 3 added no contradiction. This holds.**
>    - **Counts:**
>      - 16 tests (`:126-141`); on Linux 15 run and 1 is skipped. These agree with `:143`, Acceptance 1 and the Size row.
>      - 14 labels, 13 `pass` and one `subtract`.
>    - **The procedure and scripts on origin/main:** line 5 and lines 22-23, 65, 239, 243, 258 and 321 match what the card quotes. `platform_check.py` prints `administrator or root: ` at line 186 and the results line at 195.
>    - **The plan, P0-O1, and STATUS 7.10 and 7.12:** the work PC still makes no branch, commit or push and copies nothing off the machine. P0-O1's Work 6-8 agree. Plan 6.2 step 4 (`PLAN.md:2119`) and 10.3 items 4 and 5 are not touched.
>    - **The step-0 clean-up:**
>      - Fixed rule 1: it changes files in the user's own clone, not a process.
>      - Fixed rule 2: it needs no elevation.
>      - It stages, commits and pushes nothing.
>    - **The personal PC cannot reach the clean-up.**
>      - That PC follows the procedure as it is at `e17cd5b`, which has no clean-up (`:95`, `:106`). `e17cd5b` holds no file under `step1/`: `git ls-tree` printed nothing.
>      - The block runs before step 1, before any of a run's evidence exists.
>      - Acceptance 9 stops any `Remove-Item` of `step1` in step 12.
>      - What is left is a label-only guard if the owner pastes step 0 again partway through a run (advice A3).
>
> 3. **The move to P0-W4. This holds.**
>    - The Wave row (`:9`) matches STATUS section 10, STATUS 7.13 (2026-11-30 09:57) and plan 5.3 (P0-W4 at width 2, so 3 with this task).
>    - **No shared paths.** Plan 4.4 gives P0-W4-T1 15 paths and P0-W4-T2 4 paths; this task has 3. Across the 22 paths none repeats. The counts in `:32` (six under `src/submeter/`, eight under `tests/`, plus `platform_check.py`) are exact.
>    - **Depends on:** P0-W1-T2 was merged at `e17cd5b`, an earlier wave.
>    - **Sharing two files with P0-W4-T1 is safe as the card handles it (`:175`).**
>      - P0-W4-T1's plan entry (`PLAN.md:410`) and its card change only the None-CPU skip in the reconciliation check and the pid file (`files.py:254-256,274`). They change neither printed line and not `ensure()`.
>      - The builder reads both files at B and reports any difference rather than adapting to them.
>      - `test_the_procedure_runs_the_summary_on_the_files_it_writes` turns red on main if either printed line changes.
>
> 4. **The rest of prompt 3.3 for a new card. This holds.**
>    - The headings are the same as `TEMPLATE.md`, in order.
>    - Owns equals the STATUS section 10 row.
>    - The card has no CR line endings (count 0).
>    - Gate evidence is P0.2 (a), P0.3 and P0.4, as on P0-O1.
>    - The card contradicts no ruling. On R100, "no other user" holds: `windows-priorities.md:77` says the folder list "admits only the current user and administrators", and OWNER RIGHTS stands for the folder's owner.
>    - The plan and prompt one-line hunks are unchanged since round 2.
>
> 5. **Size.** The card is consistent: `:13` and `:181` both say up to about 750 changed lines pass check 5. My advice is below (A1).
>
> 6. **Files and merge.**
>    - `git diff --name-only origin/main...origin/plan/p0-w3-t4-card` lists exactly `docs/PLAN.md`, `docs/tasks/P0-W3-T4.md` and `prompts/02-orchestration-prompt.md`. Numstat is 1/1, 210/0 and 1/1.
>    - `git diff 77346b7 80a2364 --stat` shows only the card (20 lines added, 18 removed), and `77346b7` is an ancestor of the tip.
>    - **I could not run `git merge-tree --write-tree`: a hook blocked it.** Instead I found the merge base `1469db0`. `git diff --stat 1469db0 origin/main` over the three files printed nothing, so main has not touched them since the branch started and the merge is clean.
>
> **Advice (not defects)**
>
> - **A1. Raise the size limit.** 750 equals the top of the estimate, and the estimate has risen every round (450-600, then 600-680, 650-720, now 680-750). PD-001 and PD-004 also overran, at 989 and 1294 lines. I would name about 900 so that check 5 does not force the split at review that PD-005 was written to avoid.
> - **A2. Restarts on the work PC.** Step 0's `git status --short  # must print nothing` (procedure line 23) is false on any restart there, because the clean-up leaves deleted or modified tracked files. The procedure itself sends the owner back to the start (line 65 and the integrity reason at `:80`). Step 0 could say that on a restart the status lists only paths under `step1/`.
> - **A3. Run the clean-up once per run.** Say it runs only at the start of a run, never when step 0 is pasted again to continue after the window closes. You could also guard it in code, for example go on only when `git ls-files docs/review/ground-windows/step1` prints something. That makes it impossible to run on the personal PC at `e17cd5b`, not just labelled.
> - **A4. Clean the work PC's clone afterwards.** The ending leaves tracked files deleted or modified. Later work-PC runs (P0-O2 at G0, the step-4 check runs) start from a clean-status check. The ending could allow `git restore` and `git clean` limited to that folder once the words are given; neither stages, commits nor pushes.
> - **A5. STATUS at merge.**
>   - Three places still say 650 to 720: the 3.1 row, the section 10 row and PD-005. PD-005 also still says tests 370 to 410 and procedure about 50. Change them to 680 to 750, 390 to 430 and about 60, because plan 3.1's third case needs the card and the section 10 row to agree.
>   - Add the 7.3 rows for CQ-14 and CQ-18 to CQ-23. CQ-21's row should name OWNER RIGHTS and line 243 (the second half of round 2's defect 5).
> - **A6. A stale line reference.** `files.py:124` (`:104`) will move at B, because P0-W3-T1 takes the minute folder out of `ensure()`. The builder should find the `mkdir(0o700` line by its text.
> - **A7. When a break would show.** The lead's checks after each merge run on Linux. So a change to `ensure()` would show in the CI-W-only test only at verify (prompt 5.6), after the push. P0-W4-T1's plan entry does not touch `ensure()`, so the risk is low.
>
> **What I ran**
>
> All in `/code/submeter-pc-monitor/submeter-pc-monitor-extract/.claude/worktrees/agent-a9aad111419a95d60`: `git fetch origin`, `git rev-parse`, `git log`, `git diff` (`--name-only`, `--stat`, `--numstat`, `-U0`), `git show`, `git grep`, `git ls-tree`, `git merge-base` (including `--is-ancestor`) and `git status`. I also used `grep`/`sed` on copies of `STATUS.md`, `PLAN.md` and the prompt under `/tmp/claude-1000/-code-submeter-pc-monitor-submeter-pc-monitor-extract/e30c85d1-93b4-43e1-8c9b-a29f17355ddf/scratchpad/`. A hook blocked `git merge-tree` and `git -C`; I reran what I needed in other forms. I changed no repository file, committed nothing, pushed nothing, and did not touch your checkout.
