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
