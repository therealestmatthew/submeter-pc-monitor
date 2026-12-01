# Plan review 008: the size of the built task P0-W3-T4, and two test rows of its card

The change: branch `plan/p0-w3-t4-size`, the one file `docs/tasks/P0-W3-T4.md`, written by the plan writer (agent aed886286964ed96e) after the task was built at 1201 changed lines and its first code review returned BLOCKED on the size and on one test wording (`docs/STATUS.md` 7.13, 2026-12-01). Each round's reply is copied word for word.

## Round 1

- Reviewer agent id: ab95a81a54ac4b71b
- Date: 2026-12-01
- Branch tip read: `aca43de01b9043eed28f4fe1c80adee498cf9534`
- Verdict: PASS
- Reply (word for word):

> PASS
>
> I found no defects. Every fact on the card checks out against git and the CI run. I accept the size exception under PD-005. The two rewritten test rows describe commit 672a656. Nothing else on the card changed.
>
> **One fact from your brief has changed.** origin/main moved while I was reviewing: 126afdf, then ad0ff78, b63d73f and now 006f1de. My worktree shares refs with your checkout, so I did not fetch again. The new commit ad0ff78 ("Review P0-W3-T4 round 1") changes `docs/tasks/P0-W3-T4.md`, but only its Review notes. So "the card has not changed on main since the base" is no longer true. It does no harm: `git merge-tree --write-tree origin/main origin/plan/p0-w3-t4-size` merges cleanly (tree 5b9e5aa, exit 0). `git diff --stat origin/main 5b9e5aa` shows only the card, +6/-6, the same 8 table lines as the branch diff. The procedure is unchanged on main since c6d3043.
>
> **Advice (not defects):**
>
> - **A1. One of the two test rows was never impossible.** Only the `test_private_folders` row on main said "without `someone` in the reason". The `test_the_screen_never_shows_a_name` row said only "the reason of a failing private-folders item names no principal", which a test can meet. The test-only commit 0a88289 read that row too strictly when it asserted `"someone" not in`. The branch's own sentence (card line 179, "corrected to what the builder's commit `672a656` tests") is accurate. Your brief, STATUS 7.13 (line 455 on main 006f1de: "corrects two test descriptions the card could not be met on") and the code reviewer's defect 1 all treat both rows as impossible. When you record this, say that one row was impossible and the other was made more specific.
> - **A2. One small check was lost.** Because the fixed reason contains the word "someone", no test can check that the bare account name "someone" is absent. The `BUILTIN\Users` case (`"users" not in why.lower()`, test line 512) still catches a reader that prints the bare account name. If you ever want the full check back, plant a principal whose account name is not in the fixed text (for example `ACMECORP\mallory`). Alternatively, change the reason's wording as the code reviewer offered, but that needs a builder round.
> - **A3. The Size row's history is attributed slightly loosely.** It says the 700 to 770 estimate and the 900 figure came from "the follow-up of plan review 006". They were written in 8bae25b, titled "plan review 004's advice A1 to A4 and A6"; that follow-up branch passed plan review 006. STATUS uses the same phrase in CQ-18, PD-005 and the 3.1 row, and the card's CQ-18 says "raised from 750 on plan review 004's advice A1", so the record is not false.
> - **A4. A slip in ad0ff78 (outside this branch).** The card's Round 1 line now reads "Verdict: BLOCKED PASS, CHANGES or BLOCKED". The template text was left in.
> - **A5. Merge this branch before review 2.** The round-2 code reviewer reads the card on origin/main (prompt 3.5).
>
> **Checklist (plan change or card):**
>
> 1. **Size exception: holds, and I accept it under PD-005.**
>    - **Count:** `git diff --numstat 367f59a origin/task/P0-W3-T4` gives 60/6 for the procedure, 399/0 for the script and 736/0 for the tests. That is 1195 inserted and 6 deleted, 1201 in all, as card line 13 says. B = 367f59a matches STATUS line 87.
>    - **CI:** `gh run view 46675586921` is on head 672a656. Both checks-linux and checks-windows succeeded, each with "163 passed, 2 skipped, 1 xfailed". The Windows log shows 16 dots for the test file, so the Windows-only test ran. e16aebb is the report commit; 672a656 is the last change commit.
>    - **The row's other claims:** the test file has 16 `def test_` functions, matching the 16 rows under Tests first. The builder's report gives a reason for the test size only, as the row says.
>    - **Keeping it whole is sound.** The split by item now gains nothing. I estimated the `icacls` part from the function layout: about 56 script lines (lines 229-275 and 335-343) and about 88 test lines (221-262, 498-520, 714-736). That is roughly 145 lines, which leaves part A at about 1,055, still past L and past 900. Splitting now would cost a new card and plan review, a builder session, a code review and rework of a passing branch. The shared clean folder and the 14-label screen tests also include the private-folders item. It would delay the work PC run of P0-O1 by a wave.
>    - **The figure:** about 1,250 covers 1201 with about 4% to spare, is stated "for this branch" and "this task only and no other check", and passes check 5 ("unless the card says otherwise").
>    - **Rules:** the exception fits plan 3.1 Size, third case (origin/main docs/PLAN.md:228) and prompt 8.1 (third case, naming P0-W3-T4 and PD-005). That case does not depend on when the size was found. It needs the card and the section 10 row to size the task past L and say why, under a planning defect a plan reviewer has read.
>    - **Rule wording:** I agree that neither plan 3.1 nor prompt 8.1 needs a word changed. PLAN.md carries no size figure for P0-W3-T4 (`grep -n 'P0-W3-T4\|PD-005'` finds no figure).
>    - **STATUS lines to change at merge** (line numbers on origin/main 006f1de; on 126afdf they were 49, 244, 478, 485, 115, 108 and 454):
>      - Line 49 (3.1 row), Size column: add "finished at 1201 changed lines (procedure 66, script 399, tests 736); up to about 1,250 pass check 5 for this branch; exception read in plan review 008", and add the merge of `plan/p0-w3-t4-size` to the cards column.
>      - Line 245 (CQ-18 in 7.3): add the finished size of 1201 and the figure of about 1,250, as the card's CQ-18 (line 181) now says.
>      - Line 480 (PD-005 in section 9): add that the task was built at 1201 lines on 2026-12-01 and kept whole. Note that the split by item would now leave about 1,055 lines, so nothing is gained. Give about 1,250 as the check-5 figure and add plan review 008 round 1 (PASS) to its review column.
>      - Line 487 (section 10 row): Size, as in line 49. Its last column still says "not started (runs with P0-W4)", which is stale.
>      - Bookkeeping, needed so STATUS agrees with the merge: line 116 (`plan/p0-w3-t4-size`, which still says "not merged"; add the verdict and merge commit), line 109 (`task/P0-W3-T4`) and the 7.13 entry at line 455 (see A1).
> 2. **The two test rows: they hold.**
>    - **What 672a656 asserts:** `git show 672a656` changes only two assertions plus a comment (`git diff --numstat 0a88289 origin/task/P0-W3-T4 -- tests/` gives 3/2).
>      - Test line 509 asserts `"acmecorp\\someone" not in why.lower()`.
>      - Test line 586 asserts `"\\someone" not in reason(...).lower()`.
>      - Test line 512 (`BUILTIN\Users`: `"1 entries" in why and "users" not in why.lower()`) was already in 0a88289.
>    - The card's rows (branch lines 133 and 137) describe exactly these checks, including "in any case". The screen row matches test lines 580-586: `ACMECORP\someone` on `data`, the word `fail`, and no `zelda`, `bluefin` or `acmecorp` on the screen.
>    - **The fixed reason is unchanged:** card line 86 matches `scripts/probes/owner_summary.py:264-265` on origin/task/P0-W3-T4.
>    - **The Provides clause** at card line 86 ("this fixed text holds the word `someone`; no principal read from the file is printed") agrees with the two rows.
>    - **What was lost:** 0a88289's `"someone" not in` could never pass, so it proved nothing. The rewrite still serves the AGENTS.md name rule: the domain, the backslash form of the planted principal and a bare account name (via `Users`) are all checked. Only the bare account name of the "someone" principal cannot be checked (A2).
>    - **Card changed after the build:** acceptable here. The builder disclosed the change in its report (Questions, item 2), the round-1 code reviewer flagged it, and no assertion was weakened beyond what the card's own fixed text forces.
> 3. **Nothing else changed.** The branch diff touches only card lines 13, 86, 133, 137, 179 and 181. Owns, Work (line 102 still says an unrecognised principal "counts as someone else", which remains true), Acceptance 1-10 (15 passed and 1 skipped on Linux, 16 on Windows), Rules and the 16 tests are unchanged. The Review notes on the branch are the untouched template.
> 4. **One file, no CR, no conflicting drift.** `git diff --name-only origin/main...origin/plan/p0-w3-t4-size` lists only `docs/tasks/P0-W3-T4.md`, in one commit (aca43de). `grep -cP '\r'` gives 0 on both the diff and the file. On main since base c6d3043, the procedure is unchanged, and the card changed only through ad0ff78's Review notes, which merge cleanly (see above).
>
> **What I ran:** `git fetch origin`, `git diff`, `log`, `show`, `ls-tree` and `--numstat` over the branch, the task branch and main; `git log -p` on the card's Size row history; `gh run view 46675586921` (job conclusions and log); `git merge-tree --write-tree`, which writes objects only and moves no ref; and grep and python reads of copies in `/tmp/claude-1000/-code-submeter-pc-monitor-submeter-pc-monitor-extract/e30c85d1-93b4-43e1-8c9b-a29f17355ddf/scratchpad/`. I changed no file in the repository, committed nothing and pushed nothing. My worktree is clean at 126afdf, and I did not touch the lead's checkout.
