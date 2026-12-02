# Plan review 010: the card of P0-W5-T3, the re-sizing of the four remaining P0 cards, and the stamp-field sentence of P0-W6-T2

The change: branch `plan/p0-w5-cards`, the files `docs/PLAN.md`, `docs/tasks/P0-W5-T1.md`, `P0-W5-T2.md`, `P0-W6-T1.md`, `P0-W6-T2.md` and the new `docs/tasks/P0-W5-T3.md`, written by the plan writer (agent aa6a9a53e2db4d91a) in lead session 6 on the brief of `docs/STATUS.md` section 7.15 (Parts A, B and C). Each round's reply is copied word for word.

## Round 1

- Reviewer agent id: adc29b35a77851847
- Date: 2026-12-02
- Branch tip read: `e3042040d5cbe283eedf2b96ff16dc6b28e582b1`
- Verdict: CHANGES
- Reply (word for word):

> CHANGES
> - docs/tasks/P0-W5-T1.md:46 (branch tip e304204): the note "(line 206 since P0-W4-T1, merged at `ccc122a`; line 109 before it)" is wrong about "before it". Just before P0-W4-T1 the strict xfail was at line 173. Line 109 was its place before P0-W2-T1. Evidence: `git show ccc122a^1:tests/test_attribution.py | grep -n '^@pytest.mark.xfail'` prints `173:`, and so do `e7bca14` and `ecd9dd0`. `661bea5` prints `109:`. `ccc122a` and origin/main print `206:`, so 206 itself is right.
> - docs/tasks/P0-W5-T1.md:13 (Size row): the reason for the 1,000-line figure says "four of P0's built tasks ran past their size". At least ten of the twelve built tasks ran past their size's line range. Evidence: `git diff --shortstat <merge>^1 <merge>` gives P0-W1-T1 (S) 293, P0-W2-T3 (M) 461, P0-W2-T4 (S) 486, P0-W3-T2 (S) 166, P0-W3-T3 (S) 356 and P0-W4-T2 (M) 363, as well as the four the card counts: 989, 1294, 1201 and 817. Four is the number found past L at review (PD-001, PD-004, PD-005, PD-007), which is how K42 at PLAN.md:2887 says it. The figure the card gives stays correct; only the stated reason is wrong.
>
> Checklist (plan change or new cards):
> - P0-W5-T3 against its STATUS section 10 row and CR-002: matches. Owns is `.python-version` (created) and `tests/test_project.py` (changed). Size S (one line plus 40 to 70). `pyproject.toml`, `uv.lock` and `ci.yml` are read only, and Acceptance 6 checks that. The tests are those CR-002 describes (the file exists and names the 3.13 that CI and docs/11 name).
> - P0-W5-T3 against docs/tasks/TEMPLATE.md: every heading is present and in order. "Plan entry: none (unplanned)". No B is written. Acceptance has all five required kinds (items 1, 5, 6, 7 and 8). Questions for the lead: none. The Review notes are blank.
> - P0-W5-T3, which tests fail at the base: true. All four read `.python-version`, which is absent at main (`git ls-tree origin/main .python-version` prints nothing), so each fails with FileNotFoundError on both runners and locally. CI already runs 3.13 (ci.yml:30 and :82 `python-version: "3.13"`, :16 `UV_PYTHON_PREFERENCE: only-managed`), so the card correctly shows test 4's own assertion only by the planted UV_PYTHON=3.14 fault (Acceptance 8). These references are all correct at origin/main: test_project.py's five tests, so "9 passed" is right; ROOT, PYPROJECT, CI_WORKFLOW, RUNNERS, project_settings and jobs_and_steps; pyproject.toml:5, :36 and :44; `.gitattributes eol=lf`; and the `git grep` claim (only pyproject.toml:44 and the `platform.python_version()` header lines).
> - Part B, sizes and keeping whole: each of the four plan entries and cards sizes the task past L and says why. That is plan 3.1's first case, now listed by name in 3.1. Prompt 3.5 check 5 ("unless the card says otherwise") is met by each card's figure. The comparison figures check out: P0-W2-T4 is 486 (285+180+21), P0-W3-T3 356, P0-W4-T1 817 and P0-W2-T2 1294 (1133+161); the review's mutation script is 257 lines. Could any be split into parts checkable alone? P0-W5-T1 can be split by finding, but both halves would own core/models.py, rules.py, raw.py and rollup.py in back-to-back waves and push P0-W6-T1 into a seventh wave. P0-W5-T2 is one script with its XML. For P0-W6-T1, a split inside the wave is possible by test file, but the script's acceptance (every R110 mutant caught) holds only when all the tests exist. For P0-W6-T2, the split by file the writer considered still leaves the harness past L. The reasons given are true, and plan 3.1 asks for nothing more. I find no rule broken.
> - Check-5 figures (1,000, 950, 1,150, 1,950): each is the estimate's top plus 33 to 36%. That is not higher than needed. The only P0 task with a line estimate before build (P0-W3-T4) finished 56% over its top, and ten of twelve built tasks ran past their size.
> - Nothing a task builds is changed: no Owns line, dependency, gate number, 5.6 decision or 5.7 choice changes (the diff hunks touch only the Size cells, 3.1, 5.3, 5.5, 7.5, K30, K42, K43 and 10.1). The one added test (P0-W6-T2's stamp row, in both its plan entry and its card) is the Part C the lead asked for, and it follows the Uses sentence merged under PD-007.
> - Size counts: correct. The plan's 95 Size lines count 14 S, 50 M and 31 L (grep of `**Size:** [SML]`). P0 is 4/4/7 (S: W1-T1, W2-T4, W3-T2, W3-T3; M: W1-T2, W2-T2, W2-T3, W4-T2; L: the other seven). K30's eleven Windows-only tasks include seven of size L. K42 says 31.
> - Part C: the P0-W6-T2 card now carries the plan sentence (Uses, Work 1) and the row `test_the_prototype_snapshot_places_its_stamps_on_the_interval_clock`. Its arithmetic is right. origin = 1000 − (1,796,000,000 + 11,644,473,600) = −13,440,472,600; the new process's stamp lands at 1001, which is at least 1000 − BORN_SLACK_S, so `_born_since` is true and it is credited 0.5 (sampler.py `_born_since` and `_credit`; psutil_provider.py:43-44 and :145). Acceptance moves to 9 passed and 1 skipped on Linux, 10 on CI-W, which matches the 10 test ids.
> - No path has two owners in P0-W5: see d.
> - Every dependency is in an earlier wave: see d.
> - Nothing contradicts a ruling: R124/I73/I92 (floor 3.13) are kept, and `requires-python` stays `>=3.13`. No owner decision or 5.7 choice is overturned (see c).
>
> a. Plan 3.1 governs, so the prompt need not change before the merge. Prompt 8.1 states the case generally and points to "(plan 3.1, Size)". P0-W2-T1 there is an example, not a closed list, as PD-007 found when 8.1 named no task under its second case. Check 5 rests on "unless the card says otherwise", and each card does say otherwise.
> b. Yes, the branch corrects both: the card now cites line 206 for the xfail (true at main) and line 268 for the Restricted label in `source` (true at main; `def source` is at 265). Every other line reference in the five cards is current at origin/main: raw.py:44-48, docs/06:105-123 and :123, docs/17:36, :105 and :260, docs/15:19, docs/11:5-7 and :21-24, docs/13:42-55 and :44, R61.md:7-14, ci.yml 14-16, 27-31 and 79-83, and pyproject 5, 36 and 44. The one exception is the false "line 109 before it" note (defect 1).
> c. No. The owner's answer to Q2, "CI runs Python 3.13 only", already rules out K43's other option of running CI on both 3.13 and 3.14. The card adds no interpreter, leaves ci.yml alone and keeps `requires-python`. K43 still says "The owner chooses" and now also says the lead scheduled the task, so the lead's hold under CR-002 is a cautious choice, not something the plan requires. It changes no 5.6 decision, 5.7 choice or ruling. If the lead keeps the hold, plan 5.5 ("A second runs in P0-W5") and the card's Wave line describe the plan, not a dispatch, which is the lead's to set.
> d. No shared path or folder. P0-W5-T1 owns 12 files (5 under src/, 6 under tests/, scripts/platform_check.py), P0-W5-T2 owns 3 under scripts/probes/ and tests/, and P0-W5-T3 owns `.python-version` and `tests/test_project.py`. All 17 are distinct and none ends in `/`. Plan 4.4 and the cards' Owns lines agree. Dependencies: P0-W5-T1 needs P0-W4-T1 and P0-W3-T2; P0-W5-T2 and T3 need nothing; P0-W6-T1 needs P0-W5-T1 and P0-W4-T2; P0-W6-T2 needs P0-W5-T1 and P0-W4-T1. All are in earlier waves.
> e. Yes, it merges cleanly. `git merge-tree --write-tree origin/main origin/plan/p0-w5-cards` printed tree 1928a43ddb9ad5d31973ff440f7df426264fdade with exit 0. The branch changes only docs/PLAN.md and the five cards; main's 21 later commits touch none of the branch's files.
>
> Files read: /tmp/claude-1000/-code-submeter-pc-monitor-submeter-pc-monitor-extract/2d40f986-cca0-4aa7-86c0-502d24a94a79/scratchpad/card51.md, card52.md, card53.md, card61.md, card62.md and PLAN.md (copies from the branch tip); STATUS.md and prompt.md (copies from origin/main). Nothing was changed, committed or pushed. A hook blocked some read-only shell loops, which I ran one command at a time instead.

**After round 1 (2026-12-02, lead session 7).** The lead checked both defects against git and the record review of P0-W4, and a plan writer (agent ad1df4e14d510a821) corrected them in one new commit, `55c7c23`, which changes only `docs/tasks/P0-W5-T1.md` (2 lines added, 2 removed).

## Round 2

- Reviewer agent id: ae53f4f874db36cf3
- Date: 2026-12-02
- Branch tip read: `55c7c236afae5687fcd38dd29c6e3ff3deaf4456`
- Verdict: PASS
- Reply (word for word):

> PASS
>
> Commit 55c7c23 fixes both of round 1's defects. No other defect turned up on the branch at tip 55c7c236afae5687fcd38dd29c6e3ff3deaf4456, compared with origin/main at 22d0296. I changed, committed and pushed nothing.
>
> **The two defects from round 1**
> - **Defect 1, docs/tasks/P0-W5-T1.md:46 (where the xfail stood before P0-W4-T1): fixed.** The line now reads "line 206 since P0-W4-T1, merged at `ccc122a`; line 173 before it".
>   - `git show ccc122a^1:tests/test_attribution.py | grep -n '^@pytest.mark.xfail'` printed `173:`.
>   - The same command at `ccc122a` and at origin/main printed `206:`.
>   - `ccc122a` is "Merge P0-W4-T1" (parents a647c2a and 7c5c601).
>   - The `source` reference on the next line is also right. At origin/main, `def source` is at line 265 and the Restricted/PARTIAL return is at 268. At `ccc122a^1` they were at 262 and 265.
> - **Defect 2, docs/tasks/P0-W5-T1.md:13 (what the count of four means): fixed.** The Size row now says "four of P0's built tasks were found past L (about 600 changed lines) at review, PD-001, PD-004, PD-005 and PD-007; among them P0-W4-T1 finished 36% over L's 600 and P0-W3-T4 56% over its own estimate's upper end".
>   - STATUS section 9 on origin/main has the four: PD-001 (P0-W1-T2, 989), PD-004 (P0-W2-T2, 1294), PD-005 (P0-W3-T4, 1201, review 1 BLOCKED on size) and PD-007 (P0-W4-T1, 817, "the fourth task found past its size at review").
>   - K42 on the branch (PLAN.md:2887) says "after four P0 tasks were found past their size at review: PD-001, PD-004, PD-005, PD-007", so the card and K42 now agree.
>   - The arithmetic holds: 817/600 = 1.36 and 1201/770 = 1.56.
>   - A `git grep` on the branch for "ran past their size" or "line 109" in PLAN.md and the five cards finds nothing.
>
> **Scope of 55c7c23**
> `git diff e3042040d5cbe283eedf2b96ff16dc6b28e582b1 55c7c236afae5687fcd38dd29c6e3ff3deaf4456` shows one file, docs/tasks/P0-W5-T1.md, with 2 lines added and 2 removed:
> - the Size row (line 13): only the sentence on the four tasks changes;
> - the Reads line (line 46): only "line 109" becomes "line 173".
>
> Nothing the task builds changes: the Owns, Depends on, Tests first, Acceptance, Work, the 1,000-line figure and the estimate are all the same.
>
> **Checklist for a plan change or new cards (whole branch, 3eca5c5, e304204, 55c7c23)**
> - **Owns, Depends on, Size and OS of each card against its plan entry on the branch:** all match.
>   - P0-W5-T1: 12 paths, the same as PLAN.md:431 and :1600. Depends on P0-W4-T1 and P0-W3-T2 (plan :436). Size L, with 1,000 lines allowed, in both. OS either in both.
>   - P0-W5-T2: 3 paths, the same as plan :441 and :1601. Depends on none. Size L, with 950 lines allowed, in both (plan :446). OS Windows, evidence from the owner's machine, in both.
>   - P0-W6-T1: 9 paths, the same as plan :454 and :1605. Depends on P0-W5-T1 and P0-W4-T2. Size L, with 1,150 lines allowed (plan :459). OS either.
>   - P0-W6-T2: 2 paths, the same as plan :464 and :1606. Depends on P0-W5-T1 and P0-W4-T1. Size L, with 1,950 lines allowed (plan :469). OS Windows, with evidence in P0-O2.
>   - P0-W6-T2's "Windows (CI-W)" OS cell is already on origin/main; the branch does not change it.
> - **P0-W5-T3 against its STATUS section 10 row and CR-002:** matches.
>   - Owns is `.python-version` (created) and `tests/test_project.py` (changed). That is the Owns cell of the section 10 row and the paths of CR-002.
>   - Size S, as section 10 and CR-002's "accepted as a new task of size S" say. Depends on none. OS either.
>   - `pyproject.toml`, `uv.lock` and `ci.yml` are only read, as CR-002 says; Acceptance 6 checks it.
>   - Plan 5.5 on the branch names the task, and 7.5's row is updated.
>   - The references hold at origin/main:
>     - test_project.py has five tests, plus ROOT, PYPROJECT, CI_WORKFLOW, RUNNERS, `project_settings` and `jobs_and_steps`;
>     - ci.yml:16 is `UV_PYTHON_PREFERENCE: only-managed`, and :30 and :82 are `python-version: "3.13"`;
>     - pyproject.toml lines 5, 36 and 44 are as the card says;
>     - `git ls-tree origin/main .python-version` prints nothing, so all four new tests fail at B;
>     - STATUS E3 records Q2 "CI runs Python 3.13 only".
>   - The owner chose the pin in STATUS 7.16 (2026-12-02 11:27), so nothing holds the task any more.
> - **No path, and no path under an owned folder, has two owners in P0-W5:** true.
>   - The Owns lists of the three cards give 17 paths, each counted once (12 + 3 + 2).
>   - No path ends in `/`, and no path is a prefix of another.
> - **No path has two owners in P0-W6:** true. P0-W6-T1 and P0-W6-T2 give 11 paths, each counted once (9 + 2), and no path is a folder.
> - **Every dependency is in an earlier wave:** true. P0-W4-T1 and P0-W3-T2 come before P0-W5, and P0-W5-T1, P0-W4-T2 and P0-W4-T1 come before P0-W6. P0-W5-T2 and P0-W5-T3 have no dependencies. This matches plan 5.1 at :1789-1792.
> - **Nothing contradicts docs/review/02-rulings.md:** true.
>   - R124, I73 and I92 set 3.13 as the floor. The card keeps `requires-python = ">=3.13"` and pins 3.13, which is that floor.
>   - No ruling sets a Python version above 3.13.
>   - K43 on the branch still leaves the choice to the owner, and the owner chose the pin (STATUS 7.16).
>   - No decision of plan 5.6 and no choice of 5.7 changes.
>   - Round 1 confirmed that the diff touches only the Size cells, 3.1, 5.3, 5.5, 7.5, K30, K42, K43 and 10.1. I checked the 5.5, 7.5, K30 and K43 lines myself.
> - **Sizes past L and the line figures that pass the size check:** I rely on round 1's finding, checks (Part B) and (a). Plan 3.1 (PLAN.md:228) now names P0-W5-T1, P0-W5-T2, P0-W6-T1 and P0-W6-T2 under its first case, and each card states its own figure for check 5 of prompt 3.5.
> - **Size counts (14 S, 50 M, 31 L) and Part C (the stamp-field sentence and new test row on the P0-W6-T2 card):** I rely on round 1. I confirmed that 5.3 (:1953) says 14 S, 50 M and 31 L, and that the P0-W6-T2 diff adds the Uses sentence, the Work 1 sentence and the test row, with Acceptance moving to "9 passed, 1 skipped" on Linux and "10 passed" on CI-W.
> - **The branch merges into origin/main without a conflict:** true.
>   - `git merge-tree --write-tree origin/main origin/plan/p0-w5-cards` printed tree be7c0806fe3ac51f3e4345834d9c4ae1b6e0e400 and exited 0.
>   - The merge base is b92835c. Since then main has changed 23 files, none of them docs/PLAN.md or the five cards.
>
> The only files I wrote were read-only copies of the branch's PLAN.md and five cards and of main's STATUS.md, all in /tmp/claude-1000/-code-submeter-pc-monitor-submeter-pc-monitor-extract/2d40f986-cca0-4aa7-86c0-502d24a94a79/scratchpad/.
