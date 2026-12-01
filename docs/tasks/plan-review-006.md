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
