# Plan review 013: the cards of the inserted wave P0-W6a, with planning defects PD-008 and PD-009

The change: branch `plan/p0-w6a-cards`, the files `docs/PLAN.md`, `docs/tasks/P0-O2.md` (two places) and the new cards `docs/tasks/P0-W6a-T1.md`, `P0-W6a-T2.md` and `P0-W6a-T3.md`, written by the plan writer (agent af809e2f2e58fe549) from `docs/STATUS.md` sections 9 (PD-008, PD-009) and 10 and the lead's answers CQ-24 to CQ-34. Each round's reply is copied word for word.

## Round 1

- Reviewer agent id: a4b2064ddee2b9755
- Date: 2026-12-02
- Branch tip read: `c862decc9a574a9e1259e942ea1e61c0e2ead9d2`
- Verdict: CHANGES
- Reply (word for word):

> CHANGES
>
> 1. docs/PLAN.md, section 4.2 (lines 1477 to 1557). The branch adds P0-W6a-T1 to rows that already existed, but it adds no row for the five paths that now have two holders. Section 4.2's own rule (PLAN.md:1475) is: "The table lists every path that more than one card's Owns line names".
>    - `scripts/probes/restricted_share.py` and `tests/test_probe_step1.py`: P0-W1-T2 (PLAN.md:1577) and P0-W6a-T1 (:1611).
>    - `scripts/mutation_check.py`: P0-W6-T1 (:1605) and P0-W6a-T1.
>    - `scripts/probes/owner_summary.py` and `tests/test_probe_owner_summary.py`: P0-W3-T4 (STATUS section 10) and P0-W6a-T2 (:1612).
>    - `grep -n -E '^\| \`(scripts/|tests/test_probe)'` on PLAN.md finds only the rows for `platform_check.py`, `bulk_snapshot.py` and `test_probe_bulk.py`.
>    - `mutation_check.py` most needs a row that states its rule: each mutant's text must occur exactly once in files that other tasks hold, and no test runs the script (mutation_check.py:437-441). This is the trap that put the script on P0-W6a-T1's Owns line. P2-W1-T2's plan entry (PLAN.md:629) rewrites the gap test, whose text `"elapsed > self._gap_after_s or "` is an R110 mutant's find (mutation_check.py:80).
>    - An older omission of the same kind: `docs/review/ground-windows/step1-procedure.md` (P0-W1-T2 and P0-W3-T4) has no row either.
>
> 2. docs/PLAN.md:2015, choice C7, column "Tasks it shapes". It lists the holders of `core/models.py` (P0-W3-T1, P0-W4-T1, P0-W5-T1, P1-W1-T2, …) but not P0-W6a-T1, while the branch's 4.2 row (:1480), plan 5.5 and the card (line 154) make it a holder. Similarly, C9 at :2017 says "P0-W2 to P0-W6", and P0-W6a-T1 now carries R42/I16 work and R110's mutation script. Adding the task to these lists changes no choice.
>
> 3. docs/tasks/P0-W6a-T1.md, lines 83, 98 and 157 (the gap branch). The card limits I16 to "every non-gap batch". In a gap batch it keeps 0.0 for a process whose current reading is None, because "This 0 is not an unavailable reading stored as 0". The same branch contradicts that reason: it keeps an unreadable I/O figure as None through `_zero` (sampler.py:117: `return 0.0, _zero(now.io_read_bytes), _zero(now.io_write_bytes)`). I16 (02-rulings.md:160) makes no gap exception.
>    - After the task, in a gap batch a workload with no CPU reading still gets `cpu_s` 0.0 with `cpu_missing` 0. That is PD-008's harm, and it can be reached now: `top` uses `Sampler()` with `gap_after_s=30.0`, and its `--seconds` goes up to 60 (top.py:21, sampler.py:62).
>    - Leaving the gap rule itself to P2-W1-T2 does agree with R38, I6 and P2-W1-T2's entry ("a gap keeps its CPU and I/O deltas").
>    - Fix: in the gap branch return `None if now.cpu_s is None else 0.0`, as `_zero` does for I/O, and add a test row. The gap rule is untouched, and test_sampler.py:40-47 uses readings, so it still passes. If the lead keeps the carve-out, it narrows I16 and is the owner's to accept.
>
> 4. The reason for keeping P0-W6a-T2 whole, as written in three places: docs/STATUS.md:651 (PD-009: "so no part can be checked alone"), docs/tasks/P0-W6a-T2.md:13 ("because the screen is one script whose parts cannot be checked alone") and :160 (CQ-32). Plan review 004, round 2, defect 6 corrected this same reason for this same script under PD-005 (STATUS.md:647): a split by item exists and gives parts that can be checked alone. Here that would be part A, the item table with the `checks/` items, the `8-marked` reader, platform check, Defender, header and choice of folder; and part B, the three probe readers. The card's own earlier sentence on line 13 gives the true reason: a split puts two tasks on the same two files in back-to-back waves and delays P0-O2 by a wave, which would also make P0 two waves past its plan, the limit of stop rule 9. State that reason in all three places.
>
> 5. docs/tasks/P0-W6a-T3.md, lines 59, 62 and 112. Only the PowerShell window is required to be "started normally, not Run as administrator". Two of probe 1's three files come from the VS Code terminal and Claude Code's shell, and nothing requires those to be started normally. Each shell has the rights of the program it runs in, and neither the probe nor the screen can show elevation: `grep -n -i -E 'admin|elevat|integrity' scripts/probes/job_object.py` finds only the docstring at line 36, and `0-integrity.txt` covers only the main window. An elevated VS Code on the personal PC's administrator account (STATUS 7.16 item 3) would give probe 1 `pass` from a run that is not evidence. Fix: step 2 says VS Code and Claude Code are started normally, never as administrator, and `test_nothing_runs_elevated_and_a_block_stops_the_run` checks that step 2 says so.
>
> 6. docs/STATUS.md, the lead's record, not on the branch; to correct at merge:
>    - :57 and :659 give P0-W6a-T1 "about 330 to 480"; the card says 340 to 500 (line 13).
>    - :58 says P0-W6a-T2 has "Windows-only tests on CI-W"; the card's OS row says "No new test is Windows-only".
>    - :59 gives P0-W6a-T3 a dependency on P0-W3-T4; the card's Depends on names none.
>    - :650, PD-008's second cell, still lists `scripts/platform_check.py` and "perhaps `bulk_snapshot.py`", and not `mutation_check.py`, against the corrected section 10 row (:659).
>
> Checklist
>
> 1. Cards against the template, STATUS section 10 and their causes: all three cards have the template's 15 headings in order; Owns, Depends on, OS, Tests first and Gate evidence agree with their rows, except the bookkeeping in defect 6.
>    - The 16 paths of P0-W6a-T1 equal section 10's corrected row. The Owns change is right:
>      - The cap mutant's text `            if cpu_s > limit:` must occur once (mutation_check.py:287-293, :437-441). The task also adds two mutants, so it must own the script whatever form the cap takes.
>      - `platform_check.py` already skips None (:84, :122-130) and reads neither record.
>      - `bulk_snapshot.py` does no arithmetic on the field: it only passes `aggregate`'s result to `RawFile.write` and counts rows (:632, :638, :647), and its CPU reads are on `ProcessCounters` (:251, :817).
>      - `query.py` and `growth.py` contain no `cpu_s`, `Bucket` or `WorkloadSample`.
>    - Grep of src, tests and scripts for `.cpu_s`, `Bucket`, `WorkloadSample`, `workload(`, `workload_store`, `aggregate`, `roll_up` and `workload_samples`: the only non-owned files that use them are `tests/test_psutil_provider.py` (:174-176, :187-194, :218-219: `RawFile.write` with no workloads, and an R57 batch that is still 0.0), `tests/test_probe_bulk.py` (:289, :291: `ProcessSample` with readings), `tests/test_cli.py:23` (keys only), `scripts/platform_check.py` and `scripts/probes/bulk_snapshot.py`. mypy does not check `scripts/`.
>    - So, under strict mypy, making the two fields optional breaks only owned files: `test_attribution.py:61`, `:198`, `test_rollup.py:25` (sums), `builders.py:65-86`, `top.py:43`, `rollup.py:74`, `:79`, `:195`, and `rules.py:235-252`, `:335`. All are on the card.
>
> 2. Owners: none of the 20 paths of P0-W6a repeats. `probes-procedure.md` is beside `probes/`, not under it (4.1 rule 1). Each Owns line equals PLAN.md:1611-1613 path for path.
>    - Every dependency is on origin/main: cc55a31, d56f76c, 1eb8f70, e6b2791, 5b34f5c and fd8cf91 all appear in `git log origin/main`.
>    - P0-W6a-T3 depends only on what P0-W6a-T2's card fixes. Its tests read only the procedure and PLAN 6.2 step 4, hold the names as constants copied from T2's card and import nothing from `owner_summary.py` (Work 3, Tests first). No Acceptance step runs the script.
>
> 3. Rulings and rules, apart from defect 3:
>    - The non-gap rule is exactly I16 and R57: a current None gives None (born, older or known); an earlier None followed by a reading gives 0.0.
>    - The bucket rule matches the owner's decision (7.16 item 6): None with `cpu_missing`, and nothing added to `active_s` or `cores_hist`.
>    - I15 (None when no member has a reading), I9 (`SCHEMA_VERSION` 1, as P0-W5-T1 did), R42 (partial marked; CQ-25), frozen records (`Bucket.cpu_missing` on a `Record`) and providers unchanged all hold.
>    - A fourth P0 holder of `core/models.py` is allowed by plan 3.1 "Records" (PLAN.md:234, "or a P0 repair that changes record types"). The 4.2 rows the branch changed are correct; the missing rows and C7 are defects 1 and 2.
>
> 4. Fixed rules for T2 and T3, apart from defect 5:
>    - The work PC makes no branch, commit or push. T3's test checks that every `git add`, `git commit`, `git push` and `git switch -c` line comes after "## 9. Personal PC only", and that the restore lines are guarded and limited to `probes`.
>    - A request to elevate or a block by security software stops the run on either machine, stated in the opening and in the work-PC ending, as in P0-O1 Work 5 and 9.
>    - Probe 2 is `unavailable` unless the file holds `running as: a standard user` and nothing marked "not evidence" (bulk_snapshot.py:923-927, 1027, 1078). `IsUserAnAdmin` (:373) is False for an unelevated administrator, so the personal PC's runs count.
>    - Probe 3 with problem lines is `unavailable`, and rule 1 makes a missing or unfinished file `unavailable`.
>
> 5. Sizes:
>    - P0-W6a-T1, 340 to 500: accepted. Its parts add up, and the P0 tasks re-sized before P0-W5 finished at or under the top of their estimates (556 against 750, 620 against 700, 844 against 850, 1473 against 1450).
>    - P0-W6a-T3, 370 to 530: possible, but the test half looks low by the card's own comparison. P0-W3-T4's two procedure tests and helpers took about 100 lines (test_probe_owner_summary.py:606-708); seven tests at that rate are about 300 to 350 lines, which could take the total near 600. This is advice, not a defect: a check-5 figure under PD-009 now would avoid a BLOCKED review on size.
>    - P0-W6a-T2: keeping it whole is accepted, for the reason in defect 4. The 1,250 figure is 950 plus about a third, the rule used for the re-sized tasks, and is not higher than it needs to be.
>
> 6. PD-008 is true. The only I16 in the plan is P0-W5-T1's (PLAN.md:430, :433, "`WorkloadSample.cpu_s` stays `float`"); P0-W5-T1 does not own the sampler (:1600); the sampler never gives None (sampler.py:119, :125); and `_Total.cpu_s` starts at 0.0 (rules.py:235). Its correction is within the rules: a wave of its own (plan 5.5), named P0-W6a (prompt 5.2 step 3), with no P0-W1a run (STATUS section 4), so P0 has 7 waves, inside stop rule 9 (prompt:63).
>    - PD-009 is true about the gap (P0-O2 Work 8 at 1eb8f70 said only "Show the summary screen"), except for its stated reason (defect 4).
>    - I have now read both defects.
>
> 7. The plan changes (3.1 Owner tasks, the 3.4 heading, 4.4, the 5.3 note, 5.5, 10.1 and 10.2) are true and agree with each other: 15 planned tasks plus 5 unplanned make 20, and the 7 waves are inside 10.3 item 9. No gate number or decision of 5.6 changes, and no choice of 5.7 changes (only C7's list, defect 2). Searching for "after P0-W6" finds no stale place left.
>    - P0-O2's two changed places, the Wave row and Work step 8, add the command and name the procedure. Its item table, its words and its Acceptance are unchanged, so it measures what it measured. The screen's added `unavailable` follows `AGENTS.md`.
>
> 8. CQ-33 (a PowerShell one-liner beside the bash form) and CQ-34 (`probes-start.txt` saved) contradict nothing. P0-O2's Work has probe 1 run from Claude Code's shell on the work PC, and its Acceptance 5 and plan 3.4 list the required files without forbidding others. `probes-start.txt` holds only a timestamp and is saved through `Run`.
>
> 9. Merge: `git merge-tree --write-tree` was blocked by the hook in this session. Evidence instead: the merge base is 1eb8f70. Since then origin/main has changed only `docs/14-baseline-modules.md`, `docs/STATUS.md` and `docs/tasks/P0-W6-record-review.md`, and the branch only `docs/PLAN.md`, `docs/tasks/P0-O2.md` and the three new cards (`git diff --name-only` on each side). The sets are disjoint, so no conflict is possible. `git diff origin/main...origin/plan/p0-w6a-cards` touches only the five expected files.
>
> Note for the lead's next report to the owner (not a defect): the owner's choice in 7.16 item 5 was put as "one extra small build wave of about 200 to 300 lines". It is still one wave, but now three tasks of roughly 1,360 to 1,980 lines.
>
> Nothing was committed or pushed. My working copy is clean at 1ddbaa2; I read the files from scratch copies under /tmp/claude-1000/-code-submeter-pc-monitor-submeter-pc-monitor-extract/2d40f986-cca0-4aa7-86c0-502d24a94a79/scratchpad/br and /tmp/claude-1000/-code-submeter-pc-monitor-submeter-pc-monitor-extract/2d40f986-cca0-4aa7-86c0-502d24a94a79/scratchpad/main.

**After round 1 (2026-12-02 17:06, lead session 7).** The lead checked the five defects on the branch and found each to hold; the same plan writer applies them. Defect 3 overturns an answer of the lead's: the sampler's gap branch is not left as it is; it gives None for a current CPU reading of None, as it already does for I/O, and the gap rule itself stays with P2-W1-T2. The reviewer's advice on the size of P0-W6a-T3 is passed on too. Defect 6 is the lead's own record and is corrected in `docs/STATUS.md` in the commit that saves this note, with PD-009's reason (defect 4) and PD-008's list of paths.

## Round 2

- Reviewer agent id: a347a7f59d7ad302c
- Date: 2026-12-02
- Branch tip read: `ca5bb5f31b4f80fe1b19aac01be66e427878b801`
- Verdict: CHANGES
- Reply (word for word):

> CHANGES
>
> The five defects on the branch from round 1 are all corrected. Reading round 2 turned up two new defects on the branch (1 and 2), plus one fix the lead must make in its own record before dispatch (3).
>
> 1. docs/PLAN.md:243, :250, :252, :253, :255 and :258 (section 3.2, "Where each component is built"). The Tasks column does not list P0-W6a-T1. Section 3.2's own rule (:239) says: "The Tasks column is generated from the Advances lines of the builder cards: a task is listed against every component number its Advances line names". docs/tasks/P0-W6a-T1.md:24 names components 01, 07, 09, 10, 12 and 15. This is the same kind of defect as round 1's defect 2 (the holders listed for C7). The two earlier unplanned tasks, P0-W3-T4 and P0-W5-T3, name no component number, so this has not come up before. Fix: add P0-W6a-T1 to those six rows. No choice and no gate changes.
> 2. docs/PLAN.md:1524, the new 4.2 row for `scripts/mutation_check.py`, disagrees with :627 and :1644. The row states a rule: "A task that changes a line a mutant's `find` text names must own the script". It then names "P2-W1-T2's rewrite of the gap test" as "the next known case". But P2-W1-T2 does not own the script: its plan entry (:627) and its 4.4 line (:1644) leave it out, and the row's "Held by" column lists only P0-W6-T1 and P0-W6a-T1.
>    - Evidence that P2-W1-T2 will hit the rule: the R110 mutant's find text `elapsed > self._gap_after_s or ` is at mutation_check.py:80 and points at sampler.py:81. P2-W1-T2's Work (:629) replaces that test ("a tick is a gap past 3 times that plus 2 s"), and I6 (02-rulings.md:147) says "R38 then removes the gap branch".
>    - Fix: add `scripts/mutation_check.py` to P2-W1-T2's Owns at :627 and :1644, and to the row's third column. No other P2-W1 task owns it. Or reword the row so that P2-W1-T2's card must take the path by a plan change. As written, the plan says both that P2-W1-T2 must own the script and that it does not.
> 3. docs/STATUS.md on origin/main. This is the lead's record, not on the branch; correct it before dispatch.
>    - :59 and :662 still size P0-W6a-T3 "L, about 370 to 530". The card now says past L at the upper end, about 500 to 630, with up to about 850 passing check 5.
>    - PD-009 (:652) names only P0-W6a-T2 as past L.
>    - Plan 3.1's third case (PLAN.md:227) and prompt 8.1 need the task's section 10 row to size it past L and say why, under a planning defect that the plan reviewer has read. As things stand, P0-W6a-T3 has neither, and PLAN.md:227 now names "P0-W6a-T3, PD-009".
>    - Smaller: :57 and :660 give P0-W6a-T1 "about 340 to 500"; the card now says 350 to 520 (line 13).
>
> Checklist
>
> 1. The five branch defects (diff c862dec..ca5bb5f):
>    - (1) Corrected.
>      - Rows: I computed every path that more than one Owns line names, from plan 4.4 plus the section 10 Owns of P0-W3-T4 and P0-W5-T3. That gives 73 paths. Each has a 4.2 row whose holders equal the computed set, except three that older folder rows cover (`docs/gates/P2/owner/`, `docs/gates/P5/owner/`, `tests/fixtures/recorded/`).
>      - Holders of the seven new rows, checked:
>        - `restricted_share.py` and `test_probe_step1.py`: P0-W1-T2 (:1584) and P0-W6a-T1 (:1618).
>        - `mutation_check.py`: P0-W6-T1 (:1612) and P0-W6a-T1.
>        - `owner_summary.py` and its test: P0-W3-T4 (STATUS :658) and P0-W6a-T2 (:1619).
>        - `step1-procedure.md`: P0-W1-T2 and P0-W3-T4.
>        - `tests/test_project.py`: P0-W1-T1 (:1583) and P0-W5-T3 (STATUS :659). Adding this row is right.
>      - The row for `mutation_check.py` states the script's rule truly:
>        - `text.count(find) != 1` gives `return 1` (mutation_check.py:437-440), before the counts are printed (:457-460).
>        - There are 46 mutants: 1 control, 11 P0, so 34 R110.
>        - No file under `tests/` or `.github/` names the script (grep finds nothing).
>      - Its reference to P2-W1-T2 is defect 2.
>    - (2) Corrected. C7 (:2022) and C9 (:2024) changed only in their last column. Adding P0-W6a-T2 and P0-W6a-T3 to plan 3.1's third case (:227) is allowed: the brackets name the tasks of that case, as "P0-W3-T4, PD-005" does. It is true for P0-W6a-T2 (card :13, STATUS :58 and :661, PD-009). For P0-W6a-T3 it is true only once defect 3 is fixed.
>    - (3) Corrected.
>      - Goal :20, Provides :83, Work 2 :98, Tests first :121 and :132, Rules :158 and Questions :165 all say the same thing, and the word "non-gap" no longer appears (grep count 0).
>      - The new test fails at the base:
>        - `snap(1040, …)` sets the monotonic clock to 1040 (builders.py `snap`). 40 is more than `gap_after_s` 30 (sampler.py:62, :81), so the batch is a gap.
>        - sampler.py:116-117 returns 0.0 for pids 2 and 3, where the test expects None. Pid 1's 0.0 and `capped_deltas` 0 hold at the base and after the change.
>      - The existing test_sampler.py:40-47 has readings on both sides, so it is unchanged.
>      - Agrees with I16 (02-rulings.md:160, no gap exception) and R57 (lines 120-121 kept for the control mutant and the R57 mutant).
>      - Agrees with R38, I1 and I6: the gap rule for a process with a reading stays with P2-W1-T2, and I6's later shared delta path gives None anyway.
>      - No sampler find text is on line 117 (the finds are at mutation_check.py:66, :74, :80, :281-282 and :290).
>    - (4) Corrected. P0-W6a-T2.md:13 and :160, and PD-009 at STATUS :652, give the same reason. "Two waves past its plan, the limit" is true: stop rule 9 (prompt:63) fires at "more than two waves beyond its plan".
>    - (5) Corrected. P0-W6a-T3.md:62 says VS Code and Claude Code are started normally, never as administrator, and says why. The test row at :112 checks the text between the `## 2.` and `## 3.` headings for `VS Code`, `Claude Code`, `started normally` and `administrator`. Rules :138 agree.
> 2. Size of P0-W6a-T3: I accept it.
>    - The arithmetic holds: procedure 200 to 280 plus tests 300 to 350 is 500 to 630, and 850 is about a third above 630. This is round 1's advice applied.
>    - The reason is true for this task: the procedure is one file, and in one wave a path has one owner (4.1 rule 1), so any split puts a second task on it a wave later.
>    - PD-009 as it stands is not enough. The lead must add P0-W6a-T3 to PD-009 and size its section 10 row past L before dispatch (defect 3).
>    - If those cells give the card's Size-row reason in substance, I have read and accept it here, and the lead may record it as read in plan review 013 round 2. Any other wording needs another read.
>    - P0-W6a-T1 at 350 to 520 is under 600 and needs no exception.
> 3. CQ-33 and CQ-34: no card change is needed. Card :148 says "The card is written for each default". The defaults at :150-151 are the answers recorded in STATUS 7.3 (:281-282, "the default"). That is exactly prompt 5.2 step 2's "When the answer is the default, the card already says it".
> 4. Scope, owners and merge:
>    - ca5bb5f touches only PLAN.md and the three new cards. What a builder builds changes in two places only: the gap sentence and the new test of P0-W6a-T1, and the step-2 sentence and test assertion of P0-W6a-T3.
>    - Each Owns list equals its 4.4 line (P0-W6a-T1 16 = 16, P0-W6a-T2 2 = 2, P0-W6a-T3 2 = 2). That is 20 paths, all different, and `probes-procedure.md` sits beside the owner folder `probes/`, not under it.
>    - `git diff origin/main...origin/plan/p0-w6a-cards` touches only the five expected paths. The merge base is 1eb8f70.
>      - Since then the branch changed docs/PLAN.md, docs/tasks/P0-O2.md and docs/tasks/P0-W6a-T1.md, T2.md and T3.md.
>      - origin/main changed docs/14-baseline-modules.md, docs/STATUS.md, docs/tasks/P0-W6-record-review.md and docs/tasks/plan-review-013.md.
>      - The two lists share no file, so the branch merges without conflict. I did not run `git merge-tree`.
>    - For the rest of round 1's checklist (the cards against the template, the fixed rules for P0-W6a-T2 and P0-W6a-T3, PD-008, the other plan changes and P0-O2's two changed places), I rely on round 1.
>
> Nothing was committed or pushed, and my working copy is clean. I read the files from scratch copies under /tmp/claude-1000/-code-submeter-pc-monitor-submeter-pc-monitor-extract/2d40f986-cca0-4aa7-86c0-502d24a94a79/scratchpad/r2 (subfolders br at ca5bb5f, main at 08241bf, base at 1eb8f70).

**After round 2 (2026-12-02 17:15, lead session 7).** The five defects of round 1 are corrected. The two new ones are both in `docs/PLAN.md` and the same writer applies them: P0-W6a-T1 is added to the six component rows of section 3.2, and `scripts/mutation_check.py` is added to the Owns of P2-W1-T2, the next task that changes a line one of its mutants names. Defect 3 is the lead's record: in the commit that saves this note, PD-009 and section 10 size P0-W6a-T3 past L with the card's reason, and the sizes of P0-W6a-T1 and P0-W6a-T3 in sections 3.1 and 10 are brought to the cards'. This is a plan review, not a task review, so the two-round limit of prompt 8.1 does not hold a task; the lead asks a fresh plan reviewer for round 3, as session 6 did in plan review 005.

## Round 3

- Reviewer agent id: ad0db8f56313c6b68
- Date: 2026-12-02
- Branch tip read: `df1c3c7200a02e80b652c0724dcdf072fdd55e28`
- Verdict: PASS
- Reply (word for word):

> PASS
>
> Plan review 013, round 3. I read branch tip df1c3c7200a02e80b652c0724dcdf072fdd55e28 against origin/main 39d8dd2, with merge base 1eb8f70.
>
> **1. The two branch defects from round 2. Both are corrected.**
> `git diff --name-only ca5bb5f df1c3c7` prints only `docs/PLAN.md`.
>
> (1) Plan 3.2: corrected.
> - docs/tasks/P0-W6a-T1.md:24 names components 01, 07, 09, 10, 12 and 15.
> - df1c3c7 adds P0-W6a-T1 to exactly those six rows (PLAN.md:243, :250, :252, :253, :255, :258) and to no other row.
> - The Advances lines of P0-W6a-T2 and P0-W6a-T3 (each card's line 24) both say "No component of `docs/13-build-list.md`". So nothing is owed for them under the rule at PLAN.md:238.
>
> (2) The 4.2 row for `scripts/mutation_check.py` and the Owns lines: corrected. Both additions are true and needed.
>
> - **P2-W1-T2.**
>   - The find text at mutation_check.py:80, `elapsed > self._gap_after_s or `, is in sampler.py:81, the gap test.
>   - The task's Work (PLAN.md:629) replaces that test with "a gap past 3 times [the expected interval] plus 2 s". I6 says "R38 then removes the gap branch", so a fixed `self._gap_after_s` comparison does not survive.
>   - The path is now in the entry (:627), in 4.4 (:1644) and in the row's Held-by column, with one Work sentence.
>   - The task's Owns also cover sampler.py, raw.py, rollup.py and rules.py. Any other find text its changes remove in those files (for example the rollup's `self._active_s += interval` or `histogram.add(... interval)`, which its gap rule touches) is covered by "and any other mutant whose `find` text its changes remove".
> - **P2-W2-T2.**
>   - The mutant "provider: a process whose I/O read is refused is dropped from the snapshot" (mutation_check.py:199-204) needs `IO_DENIED + "                restricted = True\n"`. That is psutil_provider.py:257-260: `io = io_counters()` … `except psutil.AccessDenied:` / `restricted = True`.
>   - I17's applied rule (Restricted only when an attribution input is unreadable, or when the owner differs on Linux) is written into the task's Work (:662). It forbids that `restricted = True`, so the find text must go.
>   - The path is now in the entry (:660), in 4.4 (:1650) and in the row, with one Work sentence. Its "still breaks the same behaviour" is caught by the task's own first test, "A refused I/O read keeps CPU and memory".
>   - The task's other provider find texts (`- t.idle`, `self._unread += 1`) are not in the separate-reads code.
> - **One owner per wave.** In the 4.4 lines of P2-W1 (:1643-1645) and P2-W2 (:1649-1652), `scripts/` paths appear only under P2-W1-T2 (platform_check.py, bulk_snapshot.py, mutation_check.py) and P2-W2-T2 (mutation_check.py). No other task of either wave owns the path or a folder above it.
> - **What the additions change.** They change no size class (each adds a few lines of one mutant; both tasks stay L), no gate item (P0.13 and the 6.x mutation row at :2400 are unchanged), no decision of 5.6 (B6 on P2-W2-T2 is unchanged) and no choice of 5.7 (C1 to C10 at :2016-2025 do not mention the script). They follow I6 and I17 rather than contradicting a ruling.
> - **The row's last sentence agrees with plan 4.3.** The sentence (:1524) says a later task that removes another find text and whose card does not own the script asks for the script by a change request (4.3). Under 4.3 items 1 to 4 such a task does not edit the script: it files the request, the lead records it and schedules it into the next wave's holder or a new S task, and 4.3 item 2 covers whether the task may merge first. This also covers a task in a wave where another task holds the script (for example P2-W2-T4 on `rules.py` beside P2-W2-T2). The run is judged only at G0 (P0.13); at later gates it is "kept as evidence and not judged" (:2400). I accept the lead's default for P2-W3-T1, P2-W4-T2, P2-W3-T3, P3-W2-T2 and the `core/config.py` change request.
>
> **2. The size of P0-W6a-T3 in the lead's STATUS record on origin/main agrees with the card. Plan 3.1 "Size", third case, and prompt 8.1 are met for P0-W6a-T2 and P0-W6a-T3.**
>
> - **P0-W6a-T3.** The card's Size row (docs/tasks/P0-W6a-T3.md:13), PD-009 (STATUS.md:653) and the section 10 row (:663) agree:
>   - L past L at the upper end, about 500 to 630, with procedure about 200 to 280 and tests about 300 to 350.
>   - Up to about 850 pass the size check.
>   - Kept whole under PD-009, with the same reason in substance in all three: one procedure file and one test file, so a split is a second task on the same two files a wave later, which delays P0-O2 and takes P0 two waves past its plan (stop rule 9).
>   - The section 3.1 row (:59) says the same.
> - **P0-W6a-T2.** It agrees with PD-009 as corrected after round 1: 650 to 950, up to 1,250, and the back-to-back-waves reason.
>   - Its section 10 row (:662) gives "past L, kept whole under PD-009" by reference and leaves the figures to section 3.1 (:58) and PD-009. This was accepted in rounds 1 and 2, and PD-009, which the row cites, states the figures and the reason.
> - **P0-W6a-T1.** It is 350 to 520 at :57, :661 and card :13. This is under 600 and needs no exception.
> - **PD-009 has been read.** Rounds 1 and 2 read it, and this round confirms the condition round 2 set.
> - **Not a defect, for the lead's next record:** two state cells in section 10 are stale.
>   - :662 still says "plan review 013 is next".
>   - :661 says "waits for P0-W6's merges and its card", but P0-W6 is merged at `1eb8f70`.
>
> **3. Scope, owners and merge: all clean.**
> - **df1c3c7 touches no card.** Its only file is docs/PLAN.md, so the three cards and docs/tasks/P0-O2.md are as round 2 read them at ca5bb5f.
> - **Owns against 4.4.** The Owns lists of the three cards, extracted and sorted, are byte-identical (`cmp`) to the paths of 4.4's P0-W6a lines (PLAN.md:1618-1620): 20 paths, split 16, 2 and 2. `uniq -d` finds no repeated path in the wave.
> - **The two `git diff --name-only` lists from the merge base 1eb8f70:**
>   - Branch side: docs/PLAN.md, docs/tasks/P0-O2.md, docs/tasks/P0-W6a-T1.md, docs/tasks/P0-W6a-T2.md, docs/tasks/P0-W6a-T3.md. These are exactly the five expected paths.
>   - origin/main side: docs/14-baseline-modules.md, docs/STATUS.md, docs/tasks/P0-W6-record-review.md, docs/tasks/plan-review-013.md.
>   - The two sides share no file. `git merge-tree --write-tree origin/main origin/plan/p0-w6a-cards` printed one tree id (f393f82) and no conflict.
> - **Everything else is from earlier rounds.** For the rest of the checklists of rounds 1 and 2 (the cards against the template, the fixed rules for T2 and T3, PD-008, P0-O2's two changed places, CQ-33 and CQ-34) I rely on those rounds.
>
> I changed nothing, committed nothing and pushed nothing; the worktree is clean at 39d8dd2. Read-only copies of the branch, main and ca5bb5f are in /tmp/claude-1000/-code-submeter-pc-monitor-submeter-pc-monitor-extract/2d40f986-cca0-4aa7-86c0-502d24a94a79/scratchpad/r3.

**After round 3 (2026-12-02 17:21, lead session 7).** Merged at `bc14c68`. The two stale State cells of section 10 the reviewer notes are corrected in the commit that saves this note.
