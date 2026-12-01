# Plan review 006: a follow-up change to the card of P0-W3-T4

The change: branch `plan/p0-w3-t4-advice`, the one file `docs/tasks/P0-W3-T4.md`, written by the plan writer (agent a3d8ad77b2c782a29). It takes up the advice A1, A2, A3, A4 and A6 that the round 3 reviewer of plan review 004 gave after passing the card (`docs/STATUS.md` 7.13, 2026-11-30). Each round's reply is copied word for word.

## Round 1

- Reviewer agent id: afaf7592b1dbcd560
- Date: 2026-11-30
- Branch tip read: `8bae25bc554beb61a0c82ad86b069e55cda66a9b`
- Verdict: CHANGES
- Reply (word for word):

> CHANGES
>
> 1. `docs/tasks/P0-W3-T4.md:156` (Acceptance 8): a correct build no longer gives the expected output. A2 (`:107`) changes the comment on step 0's `git status --short              # must print nothing` (procedure line 23). That line will then show as a removed line in `git diff -U0 <B> HEAD -- docs/review/ground-windows/step1-procedure.md | grep -E '^-[^-]'`. Acceptance 8 allows only "prose lines …, headings, step 0's checkout line and the old step 11's heading and opening". Line 23 is none of these: the checkout line is line 22, `git switch --detach <…>`. The rule underneath ("no line of a command block of steps 1 to 10") still holds, but the expected output now contradicts the card's own Work 3. Fix: in `:156`, say "step 0's checkout line and its `git status --short` line".
>
> **Checklist**
>
> 1. **The five changes against the advice, the procedure and the scripts on origin/main: holds.**
>    - **A1.** It matches the advice ("I would name about 900"). The sum is right: 230–260 + 395–435 + about 75 gives about 700–770 (`:13`).
>    - **A2.** It is correct.
>      - After the clean-up, the status shows only ` D` / ` M` / `??` paths under `step1/`.
>      - `.gitignore` covers `.venv` and the three caches.
>      - If the owner used the optional restore, the status is empty, which is still "only paths under step1/".
>    - **A3.** It is correct.
>      - The block sits between the checkout block (procedure lines 19–24) and the setup block that defines `Run` (lines 28–55). It uses the literal path, not `$d`, which the setup block only defines later.
>      - `git ls-files` lists files in the index, so a tracked file the clean-up deleted from disk is still listed. The guard therefore stays true on a restart, and the clean-up runs again at the start of each run, as intended.
>      - The pathspec does not match the sibling `step1-procedure.md`: `git ls-tree -r --name-only e17cd5b -- docs/review/ground-windows/` prints `step1-procedure.md`, but the same with `…/step1` prints nothing.
>      - "Run once at the start of a run" holds because the clean-up is its own block, separate from the setup block.
>    - **A4.** It matches the advice ("`git restore` and `git clean` limited to that folder once the words are given").
>    - **A6.** It is correct: `git show origin/main:src/submeter/store/files.py | grep -n 'mkdir('` gives `124: folder.mkdir(0o700, …)`. No other `files.py:` line reference is left in the card.
>
> 2. **Fixed rules and standing rules: holds.**
>    - **The guard.** `git ls-tree -r e17cd5b -- docs/review/ground-windows/step1` printed nothing, so at `e17cd5b` the guard is false and the clean-up does nothing. The personal PC also follows the `e17cd5b` procedure, which has no clean-up at all.
>    - **The PowerShell line.** `if (git ls-files …) { … }` does what the card says.
>      - Empty native output is `$null`, which is false.
>      - Any non-empty string is true.
>      - If `git` fails, it prints nothing to standard output, so the guard is false.
>      - Path separators are fine: git takes `/` on Windows, and `Get-ChildItem` / `Remove-Item` take `\`.
>      - `-Force` on `Get-ChildItem` includes hidden files. The folder itself stays, and step 0's `New-Item -Force` reuses it.
>    - **The restore and clean lines.**
>      - `git restore -- <dir>` restores tracked files from the index, which equals HEAD because nothing is staged. It stages nothing.
>      - `git clean -f -d -- <dir>` removes only untracked files and folders inside that path, and leaves ignored files alone (no `-x`).
>      - In a scratch repo in my scratchpad, `git clean -n -d -- docs/review/ground-windows/step1` listed only `step1/`. It did not list the untracked siblings `step1-procedure.md` or `step1x.txt`.
>      - `--` reaches git.exe from PowerShell. The procedure already uses `-- docs/review/ground-windows/step1` at line 305.
>    - **The personal PC cannot reach them.** They sit only in the work-PC ending between the `## 11.` and `## 12.` headings, and the personal PC goes from step 10 to step 12. Its run is at `e17cd5b`, which has none of these lines.
>    - **Nothing else.** Nothing stages, commits or pushes, nothing needs elevation, and no process is touched.
>
> 3. **Nothing else in the card became false: holds, except defect 1.**
>    - Owns, Provides, Uses and Reads are unchanged.
>    - There are still 16 tests: 16 run on CI-W, and on CI-L 15 run and 1 is skipped (`:143`, `:149`). The "fails before" column of `test_the_work_pc_path_commits_nothing` is still true.
>    - Acceptance 9's new greps (`:157`) are commands with expected output.
>      - They fail when the guard is missing, when the guard comes after the `Remove-Item`, or when a `git restore` / `git clean` line is outside 11–12 or lacks the path.
>      - They pass on the card's own example.
>    - Rules `:166` and `:168` are true.
>    - In the Questions section, CQ-18 (`:181`) agrees with the Size row: 700–770 lines, up to about 900 pass.
>
> 4. **Size: consistent.**
>    - Prompt 3.5 check 5 lets the card say otherwise. Plan 3.1's third case (`PLAN.md:228`) and prompt 8.1 (`:411`) set no number. PD-005 is the planning defect behind it, and this review reads the change.
>    - The third case needs the card and the section 10 row to agree, so `docs/STATUS.md` on origin/main must change at merge on these lines:
>      - **:49** (the 3.1 row): "about 680 to 750 changed lines estimated" → about 700 to 770, with up to about 900 passing check 5.
>      - **:236** (CQ-18): "about 680 to 750 in round 3", and "lets up to about 750 changed lines pass" → 700 to 770 and 900.
>      - **:435** (PD-005), three places:
>        - "the card's estimate is about 680 to 750 (script 230 to 260, tests 390 to 430, procedure about 60)" → 700 to 770, tests 395 to 435, procedure about 75.
>        - "up to about 750 changed lines pass check 5" → 900.
>        - The closing clause "taken up in a follow-up change" → record the merge.
>      - **:441** (the section 10 row): "about 680 to 750 changed lines, of which up to about 750 pass" → 700 to 770 and 900.
>    - `:417` and `:421` are dated log entries and stay as they are. `:421` already says 900.
>
> 5. **Files: holds.**
>    - `git diff --name-only origin/main...origin/plan/p0-w3-t4-advice` → `docs/tasks/P0-W3-T4.md` only; numstat 11/11.
>    - One commit, `8bae25b`, on top of `9bd5d4c`. `git diff --stat 9bd5d4c origin/main --` the card and the procedure printed nothing, so the merge is clean.
>    - The card at the tip has no CR characters (`tr -cd '\r' | wc -c` → 0).
>
> **Advice (not defects)**
>
> - **A. A side effect of the guard.**
>   - If the lead names a work-PC commit where no `step1/` file is tracked, a restart does not clear the earlier attempt's untracked files.
>   - A step skipped on the restart would then show that attempt's word under the new run's header.
>   - It can never be the personal PC's word, so the card's stated reason still holds.
>   - Either name a commit that holds the personal PC's files, or have step 0 say to run the ending's `git clean` line before a restart in that case.
> - **B. `git restore` errors where nothing is tracked.** At a commit with no tracked `step1/` file, `git restore -- docs/review/ground-windows/step1` prints "pathspec … did not match any file(s) known to git". This is harmless, but the procedure could say so, or guard it the same way.
> - **C. A prose line can satisfy the guard check.** Both `test_the_work_pc_path_commits_nothing` (`:140`) and Acceptance 9 accept the `git ls-files …` text "on a line before" the `Remove-Item`. A prose sentence quoting it would pass even with an unguarded command. Requiring it inside the same fenced block would close this.
> - **D. The overrun figure is now low.** "to save roughly 50 to 150 lines over L" (`:13`, and PD-005) is now 100 to 170 over L at 700–770.
> - **E. A restart at a different commit can be refused.** If the lead names a new commit, `git switch --detach` may refuse while tracked `step1/` files are deleted locally and differ between the commits. The optional restore, run before switching, avoids this.
>
> **What I ran:**
> - `git fetch origin`; `rev-parse`, `log`, `diff` (`--name-only`, `--numstat`, `--stat`) and `show` over the range.
> - `git show` of plan review 004, the procedure, `files.py`, `.gitignore`, `.gitattributes`, `PLAN.md` and the prompt, read with greps.
> - `git ls-tree` at `e17cd5b` and origin/main.
> - `git ls-files` and `git clean -n` (dry run) in my working copy, and the `git clean -n` test in a scratch repo under `/tmp/claude-1000/-code-submeter-pc-monitor-submeter-pc-monitor-extract/e30c85d1-93b4-43e1-8c9b-a29f17355ddf/scratchpad/cleantest`.
> - The CR count with `tr`.
>
> A hook blocked my first two combined commands, so I ran them as separate commands. I changed no file in the repository, and committed and pushed nothing.

## Round 2

- Reviewer agent id: ae751b45d3ae4e81c
- Date: 2026-12-01
- Branch tip read: `7f1a50e63629f9d16b91315169f3bed1b90a5339`
- Verdict: CHANGES
- Reply (word for word):

> CHANGES
>
> 1. **`docs/tasks/P0-W3-T4.md:113` against `:107`: the card gives the restore lines two conditions that conflict.**
>    - `:107` (advice A and E) says step 0's work-PC text tells the owner to run the ending's restore lines "before any restart on the work PC (a new run after an earlier attempt there)".
>    - `:113` still requires the ending to say "plainly … that they are run only after the owner has given every word to the lead".
>    - **Evidence that the case happens.** The procedure on origin/main restarts a run before step 11 ever shows a word. Line 66: "`High Mandatory Level` means the window is elevated: close it, open PowerShell normally and start again". An attempt can also simply break off.
>    - **What goes wrong.** In those cases the owner has no words to give. If they follow the ending's condition, they skip the restore. That brings back the two problems A and E were meant to fix:
>      - At a commit that tracks nothing under `step1/`, the earlier attempt's untracked files stay. A step skipped on the new run then shows that attempt's word under the new run's header.
>      - At a new commit, `git switch --detach` may be refused.
>    - **Fix.** In `:113`, after "run only after the owner has given every word to the lead", add: "or at the start of a restart, as step 0 says, when the earlier attempt's output is discarded".
>
> **Checklist**
>
> 1. **Round 1's defect is answered: holds.**
>    - `:156` now allows "step 0's checkout line and its `git status --short` line". Those are procedure lines 22 and 23, the two command lines Work 3 changes in step 0 (`:107`).
>    - Everything else Work 3 changes in step 0 is either prose (lines 17 and 26, the restart note) or added lines. Added lines never match `^-[^-]`.
>    - The list of allowed removals is closed. Every other step-0 setup line (28–55) is therefore still forbidden, and "no line of a command block of steps 1 to 10" still stands.
>
> 2. **Advice A to E as taken.**
>    - **(A, E): correct in substance, but see defect 1.**
>      - The order the note gives works: restore, then `cd`/fetch/switch, then status, then the guarded clean-up, then setup.
>      - `git restore` brings back tracked `step1/` files that were deleted or modified locally, so `git switch` is no longer refused. `git clean -f -d` removes untracked earlier output, which covers both A and the case where the new commit tracks files the old one did not.
>      - After a restore, step 0's `git status --short` prints nothing. That still fits the carve-out at `:107` ("lists only paths under `step1/`").
>    - **(B): correct.**
>      - `if (git ls-files docs/review/ground-windows/step1) { git restore -- … }` behaves as the card says. Empty native output is `$null`, which is false. `ls-files` reads the index, so files deleted on disk are still listed.
>      - `git ls-tree -r --name-only e17cd5b -- docs/review/ground-windows/step1` printed nothing (0 lines). At `e17cd5b` the restore is therefore skipped and prints no "did not match" error.
>      - `git restore` without `--staged` only writes the working tree.
>    - **(C): correct.**
>      - The test (`:140`) requires one line inside a fenced PowerShell block that starts (after indentation) with `if (git ls-files docs/review/ground-windows/step1) {` and holds `Remove-Item` and the path. It also requires the restore line to carry the same guard inside a fenced block.
>      - Acceptance 9 (`:157`) uses `^ *if \(git ls-files …\) \{.*Remove-Item` and puts the fence lines `^```` beside the `## 0.`/`## 1.` headings. Step 0's blocks start at column 0, so the fence lines are found.
>      - A prose sentence cannot satisfy either check. The card's own example line passes both.
>    - **(D): correct.** At 700–770 lines against L's 600, the overrun is 100–170 (`:13`).
>
> 3. **Fixed and standing rules: hold.**
>    - On the work PC nothing stages, commits or pushes:
>      - `ls-files` only reads.
>      - `restore` without `--staged` writes only the working tree.
>      - `clean` touches only untracked files and leaves ignored ones (no `-x`).
>    - Nothing needs elevation, and no process is changed.
>    - Every pathspec is `docs/review/ground-windows/step1` or its backslash form. That path does not match the sibling `step1-procedure.md`, as round 1 tested.
>    - **The personal PC.**
>      - It runs the procedure as it is at `e17cd5b`. On origin/main, that procedure's only git write lines are at 293, 304, 314 and 315, all in the commit step, and it has no `restore`, `clean` or restart note.
>      - In the new procedure, the restore lines sit between `## 11.` and `## 12.`, and the personal PC goes from step 10 to step 12.
>      - The restart note is worded as "Step 0's work-PC text … before any restart on the work PC" (`:107`), so it cannot be read as applying to the personal PC.
>      - Even if misapplied, it runs before step 0 of a new run, so it deletes only an abandoned attempt's output.
>
> 4. **Nothing else became false: holds, apart from defect 1.**
>    - Owns, Provides, Uses and Reads are unchanged.
>    - There are still 16 tests: 16 on CI-W, and 15 run plus 1 skipped on CI-L (`:143`, `:149`). The "Fails at B" column of `:140` still holds.
>    - Acceptance 1–10 are each a command with expected output that passes on a correct build and fails on a wrong one. Acceptance 8 and 9 were checked above.
>    - The Rules at `:166` and `:168` cover the restore.
>    - CQ-18 (`:181`) agrees with the Size row: about 700 to 770, and up to about 900 pass.
>
> 5. **Files and line endings: hold.**
>    - `git diff --name-only origin/main...origin/plan/p0-w3-t4-advice` → `docs/tasks/P0-W3-T4.md` only (numstat 12/12).
>    - `git diff --stat 9bd5d4c origin/main --` the card and the procedure printed nothing, so the merge is clean.
>    - The CR count in the card at the tip is 0.
>
> **Advice (not defects)**
>
> - **Step 0's prose wording.** If step 0's restart note names `git restore` or `git clean` in prose, `test_the_work_pc_path_commits_nothing` and Acceptance 9 fail, because they take every line containing those words as a command line. `:107` already says step 0 "does not repeat them". Saying outright that step 0 calls them "the restore lines" without the words `git restore`/`git clean` would spare the builder a red test.
> - **A note that is never checked.** No test or acceptance item checks that the restart note exists. Only the review of the build would see it missing.
> - **Continuing a run.** The note could add "not when continuing a run after the window closed", as the clean-up text does at `:108`. Misread, it only deletes files, which then show `unavailable`; it never produces a wrong word.
> - **`git status` comment.** Since the restore now comes before every restart, the comment could simply say "must print nothing" for every run.
> - **Running from the repository root.** The restore lines use relative paths, so they must run after `cd <your clone>`. Procedure line 10 says this for every block.
> - **STATUS figures for the lead's merge commit.** At merge, `docs/STATUS.md:437` (PD-005) needs its "50 to 150 lines over L" changed to 100 to 170 (D), on top of the lines round 1 listed (`:49`, `:236`, `:437`, `:443`).
>
> **What I ran:**
> - `git fetch origin`, then `rev-parse`, `log`, `diff` (`--name-only`, `--numstat`, `--stat`, `--word-diff`) over `origin/main...origin/plan/p0-w3-t4-advice` and `8bae25b..7f1a50e`.
> - `git show` of the card at the tip, of `plan-review-006.md`, of the procedure on origin/main (read with grep and sed) and of `docs/STATUS.md` (grep).
> - `git ls-tree` at `e17cd5b` and origin/main.
> - The CR count with `tr`.
>
> A hook blocked one combined command, so I ran its parts separately. I changed no file, and committed and pushed nothing.

## Round 3

- Reviewer agent id: a1e57af369840e07e
- Date: 2026-12-01
- Branch tip read: `38e64bca9564e712aeb447b9fd0f7838b0a0920d`
- Verdict: PASS
- Reply (word for word):

> PASS
>
> The third commit fixes round 2's defect and adds no new defect to the card. Line numbers below are at the branch tip `38e64bc`, in `docs/tasks/P0-W3-T4.md`.
>
> **Checklist**
>
> 1. **Round 2's defect is answered: holds.** All five places now agree on when the restore lines run and where the words `git restore` and `git clean` may appear.
>    - **Step 0's restart note (`:107`).** The restore lines run at the start of a restart, when the earlier attempt's output is thrown away, and never when continuing a run after the window closed. They run from the repository root, before `git switch --detach`. The note must use the fixed phrase `restore lines` and must not contain either git command word.
>    - **The clean-up (`:108`).** It runs once at the start of a run and never when continuing. That matches the note's restart and continue cases.
>    - **The work-PC ending (`:113`).** The lines run "only after the owner has given every word to the lead, or at the start of a restart, as step 0 says". That is the wording round 2 asked for. The ending's own prose says "the restore lines" and keeps the two command words inside the fenced block.
>    - **`test_the_work_pc_path_commits_nothing` (`:140`).** Every `git restore` or `git clean` line must sit in a fenced block between the step 11 and step 12 headings. Step 0 must contain `restore lines`.
>    - **Acceptance 9 (`:157`).** It makes the same two checks with `grep`.
>    - No line of the card still says "only after the words are given" without the restart case.
>
> 2. **The new restart-note check: holds.**
>    - **No accidental match today.** `git show origin/main:docs/review/ground-windows/step1-procedure.md | grep -n -i -E 'restore|clean'` prints nothing. So nothing in step 0 at B, and nothing else the card requires in step 0, contains the phrase.
>      - The `git status` comment uses "on a restart (any run after the clean-up below has run once)".
>      - The clean-up text and the checkout text have no such phrase.
>    - **No accidental break.** The note has to mention `git switch --detach`. That does not match `git (add|commit|push|switch -c)`, because `switch --` is not `switch -c`.
>    - **Prose stays on one line.** The procedure keeps each paragraph on one line, so the phrase cannot be split across two lines.
>    - **The grep is a command with expected output.** `grep -n -E '^## (0|1)\.|restore lines'` should give at least one `restore lines` line between `## 0.` and `## 1.`. `^## 1\.` does not match `## 10.`, `## 11.` or `## 12.`.
>    - **Tried on a sample procedure.** I piped a sample through `printf` (no file written):
>      - With the note: `1:## 0.`, then `2:…restore lines…`, then `11:## 1.`. Pass.
>      - With the note line removed: `1:## 0.`, then `10:## 1.`. The only other match is the ending's "The restore lines" at line 13, after `## 1.`. Fail, as it should.
>
> 3. **Fixed and standing rules: hold.**
>    - **Nothing leaves the work PC.** Nothing there stages, commits or pushes:
>      - `git ls-files` only reads.
>      - `git restore` without `--staged` writes only the working tree.
>      - `git clean -f -d` has no `-x`, so it leaves ignored files alone.
>    - **No elevation and no process changes.**
>    - **Every path is limited to `step1`.** Every path given to these commands is `docs/review/ground-windows/step1` (or the same path with backslashes). Round 1 showed it does not match the sibling `step1-procedure.md`. Run from anywhere other than the repository root, the relative path matches nothing.
>    - **The personal PC cannot reach these lines.**
>      - Its run uses the procedure at `e17cd5b`, which has no restart note, no clean-up and no restore lines. `git show origin/main:…step1-procedure.md | grep -n -i -E 'restore|clean'` prints nothing, and its headings run from `## 0.` to `## 11.` with no `## 12.`.
>      - In the new procedure, the note sits in step 0's work-PC text and the restore lines sit between `## 11.` and `## 12.`, which the personal PC skips by going from step 10 to step 12.
>
> 4. **Nothing else in the card became false: holds.** I read the whole card for contradictions.
>    - **Tests.** There are still 16 rows (`:126`–`:141`). The new check is an extra assertion inside an existing test, so the counts stand: 16 on CI-W, and on CI-L 15 run and 1 is skipped (`:143`, `:149`). The "Fails at B" column of `:140` is still true.
>    - **Acceptance 1 to 10.** Each is still a command with expected output. Acceptance 8 still holds because the restart note is new prose, which never matches `^-[^-]`.
>    - **Rules, Questions and size.** `:166`–`:175` are not contradicted. The Size row and CQ-18 (`:13`, `:181`) agree: 230–260 + 395–435 + about 75 makes about 700 to 770. Up to about 900 pass the size check, about 100 to 170 lines over L.
>    - **The base did not move.** `git diff --stat 8bae25b^ origin/main -- docs/tasks/P0-W3-T4.md docs/review/ground-windows/step1-procedure.md` prints nothing, so the branch's base still matches origin/main for both files.
>
> 5. **Files and line endings: hold.**
>    - `git diff --name-only origin/main...origin/plan/p0-w3-t4-advice` lists only `docs/tasks/P0-W3-T4.md`; numstat is 12/12.
>    - There are three commits: `8bae25b`, `7f1a50e` and `38e64bc`.
>    - `git show 38e64bc:docs/tasks/P0-W3-T4.md | tr -cd '\r' | wc -c` prints 0.
>
> **Advice (not defects)**
>
> - **A. `:166` (Rules, fixed rule 1)** still says "optionally after the words are given, restore that folder". It does not say "only", so it is not false, but it leaves out the restart case. Adding "or at the start of a restart" would match `:113`.
> - **B. `:95` (Provides, the procedure)** lists step 0's changes as "the checkout per machine, and the work PC's removal of the files already in `step1/`". It could also name the restart note and the `git status` comment.
> - **C. The check for `restore lines` is case-sensitive** (the test as written, and `grep` without `-i`). A builder who starts a sentence with "Restore lines" would fail it. `:107` already fixes the lower-case phrase. Saying "in lower case" would remove the doubt.
> - **D. "(procedure line 10)" in `:107` and `:113`** points the builder to the rule. The procedure's own text should not copy that line number, because Work 3's new opening may move it. It could say "as the rules for every step say" instead.
> - **E. The `git status` comment (`:107`)** now prints nothing on almost every restart, because the restore lines run first. "Lists only paths under `step1/`" still covers that case, so this only repeats round 2's advice.
>
> **What the lead must change in `git show origin/main:docs/STATUS.md` at merge, so the size figures agree with the card**
>
> - **Line 49** (the section 3.1 row): "about 680 to 750 changed lines estimated (650 to 720 before round 3 of plan review 004)" becomes about 700 to 770 (680 to 750 before the follow-up). Optionally add "up to about 900 pass check 5".
> - **Line 236** (CQ-18):
>   - "(about 650 to 720 changed lines, and about 680 to 750 in round 3)": add "about 700 to 770 after the follow-up".
>   - "lets up to about 750 changed lines pass": change 750 to 900.
> - **Line 438** (PD-005), four places:
>   - "After round 3 the card's estimate is about 680 to 750 (script 230 to 260, tests 390 to 430, procedure about 60)": add the follow-up's figures, about 700 to 770 (script 230 to 260, tests 395 to 435, procedure about 75).
>   - "up to about 750 changed lines pass check 5 of prompt 3.5": change 750 to 900.
>   - "to save roughly 50 to 150 lines over L": change to 100 to 170 (at 700 to 770).
>   - The closing "taken up in a follow-up change to the card (section 7.13)": record the merge and its commit.
> - **Line 444** (the section 10 row): "about 680 to 750 changed lines, of which up to about 750 pass" becomes about 700 to 770, of which up to about 900 pass.
> - **Line 107** (the `plan/p0-w3-t4-advice` branch row) has no size figure, but its "not merged … revising it for round 3" needs the usual merge record.
>
> **What I ran:**
> - `git fetch origin`, then `rev-parse`, `log`, `diff` (`--name-only`, `--numstat`, `--stat`, `--word-diff`, `-U0`) over `origin/main...origin/plan/p0-w3-t4-advice` and `7f1a50e..38e64bc`.
> - `git show` of the card at the tip, of `docs/tasks/plan-review-006.md`, of the procedure on origin/main (read with `sed` and `grep`) and of `docs/STATUS.md` (read with `grep` and `sed`).
> - The CR count with `tr`, and the `grep` simulation on text piped through `printf`.
>
> A hook blocked three commands: one that wrote into the scratchpad, one combined command, and one that used `merge-base`. I ran their parts separately without writing files, and found the base with `8bae25b^` instead. I changed no file, and committed and pushed nothing. The only file read is `docs/tasks/P0-W3-T4.md` on `origin/plan/p0-w3-t4-advice`.
