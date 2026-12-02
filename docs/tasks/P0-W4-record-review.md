# Record review of wave P0-W4

Range: B `367f59a2089f417474f4a48cb2cca82aae46fd77` to the record `5370aa0` (`Record P0-W4`). Each reply is copied word for word. "Branch tip read" below is the record commit the reviewer read.

**State on 2026-12-02 08:34, lead session 7: defects 2 to 6 of round 1 are corrected in `docs/STATUS.md` by the commit `Correct the record of P0-W4 after its review's round 1` (defect 2: section 10's row of P0-W3-T4; 3: RQ-41; 4: the P0-O1 row; 5: section 12; 6: CR-002 in section 8, cited in section 10); defect 1 was met by `a770c9d`. Round 2 is asked of a fresh plan reviewer on the range from `367f59a` to that commit.**

**State when lead session 6 ended: round 1 returned CHANGES with six defects, all bookkeeping in `docs/STATUS.md`. None is corrected yet. Lead session 7 corrects them and asks for round 2 (`docs/STATUS.md` 7.15). Defect 1 (no branch row for `plan/p0-w5-cards`) was already met by commit `a770c9d`.**

## Round 1

- Reviewer agent id: a324b31b3fcfa43e3
- Date: 2026-12-01
- Branch tip read: `5370aa0148f0e329410da31c1d8b498d0e55e79b`
- Verdict: CHANGES
- Reply (word for word):

> CHANGES
>
> The merges, plan merges, docs/14 hunks, CI facts and commit kinds all hold. Six defects remain. They are all in `docs/STATUS.md` at R (5370aa0), and all are bookkeeping.
>
> 1. **`docs/STATUS.md`:94-118 (section 3.3): no row for `plan/p0-w5-cards`.**
>    - The plan writer aa6a9a53e2db4d91a was dispatched before R: line 17 (Next action) names it, and its worktree `.claude/worktrees/agent-aa6a9a53e2db4d91a` exists.
>    - Prompt section 4 (table row "Dispatches, branches…") and the 3.3 header both say a row is "added when that agent is dispatched".
>    - `grep -n p0-w5-cards` on STATUS at R finds only lines 17, 480 and 514. The branch is not on `origin` yet (`git ls-remote origin 'refs/heads/plan/*'`: nine plan branches, all with rows). Prompt 11.4 steps 9 and 10 would fail the moment it is pushed.
>
> 2. **`docs/STATUS.md`:513 (section 10, P0-W3-T4): the state still says "review 2 PASS; merged next (runs with P0-W4)".**
>    - It was merged: `git log -1 --format='%P %s' e6b2791` gives "2cee23c… e16aebb… Merge P0-W3-T4: The step-1 summary screen".
>    - Section 3.1 line 49 says "merged". Prompt 5.7 step 1 and section 14 (record step: "unplanned tasks") require the update.
>
> 3. **`docs/STATUS.md`:374 (RQ-41): the list of the lead's own docs/14 corrections leaves one out.**
>    - The missing hunk is the overview table's Imported-by cell of `providers.psutil_provider` (`docs/14-baseline-modules.md`:68 at R, "cli" changed to "cli, store.files").
>    - Neither report gives that line. P0-W4-T1's "Line 281" is the module section's Imported-by, which is applied at docs/14:281.
>    - The value itself is right (`src/submeter/store/files.py`:25 `from submeter.providers.psutil_provider import boot_id, start_stamp`). RQ-41 exists so that every hunk not taken from a report is listed, so the list must be complete.
>
> 4. **`docs/STATUS.md`:62 (P0-O1 row): "P0-W3-T4 was merged at `e6b2791` on 2026-12-01 10:26" is the wrong time.**
>    - The merge commit is dated 10:24:17 (`git log -1 --format=%ad e6b2791`).
>    - Line 49 (3.1) and the section 11 row both say merged 10:24.
>    - 10:26 is when the record commit 676b7e3 was made and the commit was named (CQ-13 rightly says "Named on 2026-12-01 10:26").
>
> 5. **`docs/STATUS.md`:559 (section 12): "since P0-W2 there is one skip on CI-L and on the lead's Linux machine" is now false.**
>    - CI run 46681238111, checks-linux, prints three SKIPPED lines: `tests/test_probe_job_object.py:143`, `tests/test_probe_owner_summary.py:721` and `tests/test_psutil_provider.py:102`.
>    - Line 557 of the same section says so, and the merge checks of 3.1 lines 50-51 show 3 skipped on Linux.
>
> 6. **`docs/STATUS.md`:514 (section 10, P0-W5-T3): the unplanned task cites no change request and no failure investigation.**
>    - Its cause is "a finding of the Windows setup walkthrough". That walkthrough is a scratchpad file sent to the owner, not in the repository (7.13, 10:08).
>    - The rules: prompt 3.2 has the section 10 Owns line written "from the failure investigation or change request it came from". Prompt 5.2 step 3 limits unplanned tasks to fix tasks and accepted change requests (plan 5.5).
>    - Without a source, the plan reviewer of `plan/p0-w5-cards` has nothing but this row to check the card against.
>    - Smallest fix: record it as CR-002 in section 8 (requester: the lead, from the 7.13 entry of 10:08; paths `.python-version` and `tests/test_project.py`; the exact change; accepted as a new size-S task under plan 4.3 item 4), and cite CR-002 in the row.
>    - The decision itself is the lead's: no ruling, dependency, 5.6 decision or 5.7 choice changes, and owner answer Q2 (3.13 in CI) and docs/11 already name 3.13.
>
> **Two things outside the defects:**
> - **The record is already on `origin`.** `origin/main` is now at 0b9c377 ("Record end of lead session 6"), whose parent is R. This departs from prompt 5.7 step 3. It happened after this review was dispatched and is logged in 7.13 (10:44) and 7.15. Corrections for the defects above now have to go forward as new commits.
> - **One commit is outside section 4's listed kinds.** 3c020d2, titled "Record the merge of the size exception…", also changes one line of `docs/tasks/P0-W3-T4.md`: the round 1 verdict line, from the template text to "BLOCKED". Only Review notes changed (`git show 3c020d2 -- docs/tasks/P0-W3-T4.md`: one line), the lead writes Review notes (prompt 4), and it is logged in 7.13 at 10:19. Only the commit title is off; I do not count it as a defect.
>
> **Checklist (record commit after a wave, range 367f59a..5370aa0)**
>
> 1. **Task merges: hold.**
>    - Paths: each merge changes only paths on its card's Owns line.
>      - e6b2791 changes the 3 paths on the Owns line of `docs/tasks/P0-W3-T4.md`.
>      - ccc122a changes 15 paths, each among the 15 Owns lines of P0-W4-T1.md:28-42.
>      - a9a0397 changes `docs/08-configuration.md`, `src/submeter/core/config.py` and `tests/test_config.py`, all on P0-W4-T2.md's Owns line.
>    - Second parents e16aebb, 7c5c601 and 23b81c5 equal the `ls-remote` tips and the tips the PASS reviewers name.
>    - Each merge's first parent descends from its PASS review commit: 2cee23c, a647c2a, and b63d73f via a82a291.
>    - Order: P0-W3-T4 (10:24:17), then P0-W4-T1 (10:35:49), then P0-W4-T2 (10:36:33), which is ascending task id.
>    - The size exceptions were on main before the round 2 reviews: 27664c9 (10:19:27) before 2cee23c (10:23:57), and 446e307 (10:33:45) before a647c2a (10:35:36). Both round 2 replies say they read the exception on origin/main.
>    - The review commits replace only the template's empty fields (their removed lines are only "Reviewer agent id / Date / Verdict").
> 2. **Plan merges: hold.**
>    - f80adc9 changes only `docs/proposals/rust-collector-transition.md`, identical to 9c23711 (plan-review-005 round 8 PASS at 9c23711).
>    - 27664c9 changes only `docs/tasks/P0-W3-T4.md`. It differs from aca43de only by main's round 1 Review notes (`git diff aca43de 27664c9`). The branch changed only that file since its merge base c6d3043. Plan-review-008 passed tip aca43de.
>    - 446e307 changes `docs/PLAN.md` and `docs/tasks/P0-W4-T1.md`, both identical to 98e105d (`git diff --stat 98e105d 446e307` lists neither). Plan-review-009 passed tip 98e105d.
> 3. **docs/14: holds, except RQ-41's list (defect 3).**
>    - R is the only commit in the range that touches the file.
>    - Report lines:
>      - Every P0-W4-T2 line (64, 187, 193, 194, 196, 197, 203) is applied word for word.
>      - Every P0-W4-T1 line (135-160, 260-281, 285-298, 307/315, 332-350, 355 and the new line after 365, Component test files, builders.py) is applied. Several long sentences were split, but no fact was changed or dropped.
>      - P0-W3-T4: "none", and none applied.
>      - No report line was left out.
>    - Line counts: `git show 5370aa0:<file> | wc -l` gives 291, 453, 308, 154, 285, 296 and 355, as written. The eight untouched modules also match.
>    - The cli package: 44+75+36+44+30+50 = 279, in both places.
>    - Overview imports: the store.files Imports cell and the psutil_provider Imported-by cell agree with `git grep` of the imports.
>    - Test sentence: CI run 46681238111 shows "collected 253 items" and "249 passed, 3 skipped, 1 xfailed" on both jobs. The skips per runner are exactly as the sentence names them.
>    - Whether the lead's corrections are acceptable: yes. The lead is the file's only writer (plan 4.1 rule 5, 4.2, prompt 3.1). docs/14 does not go through plan branches (prompt 4). The record step is the one commit plan 4.1 rule 6 has a fresh reviewer read. Waiting for a builder (RQ-14, RQ-27) left known-false counts that no builder owns or can be asked to fix. This holds as long as each such hunk is a fact checkable from git or CI and is listed in full, which is why defect 3 matters.
> 4. **STATUS against the facts: holds, except defects 1, 2, 4, 5 and 6.**
>    - 3.1: the agent ids, rounds, verdicts, times and merge commits of the three rows match the cards' Review notes and `git log`.
>    - 3.2: the three worktree paths match the reports, and those worktrees are gone from `.claude/worktrees/`.
>    - 3.3: every `origin` branch has a row with the right tip and state; `plan/p0-w5-cards` is missing (defect 1).
>    - Section 4 row P0-W4:
>      - B 367f59a: run 46673199381 succeeded in both jobs, Linux "148 passed, 1 skipped, 1 xfailed".
>      - Dispatch commit 70b6fa7.
>      - I a9a0397: run 46681238111 succeeded, checks-linux 31 s and checks-windows 94 s (started/completed times).
>    - Run 46678755076 on e6b2791 succeeded in both jobs (22 s and 36 s), each "163 passed, 2 skipped, 1 xfailed".
>    - 7.3: CQ-11, CQ-13 and CQ-18 agree with the merges and plan review 008.
>    - 7.8: RQ-29 to RQ-31 match P0-W4-T2's questions 1-3. RQ-32 to RQ-37 match P0-W4-T1's questions 1-7 and the reviewers' notes. RQ-38 to RQ-40 match P0-W3-T4's questions 2-4.
>    - Section 9: PD-005, PD-006 and PD-007 agree with plan reviews 008 and 009, the numstats (817 = 680+137; 713 and 709 explained) and CI run 46676691279.
>    - Section 11: the times match the reports' UTC times minus 5 h and the commit dates.
>    - Section 12: matches the CI log, except line 559 (defect 5).
>    - Section 1: Wave, B, Next action and Updated agree with the above.
>    - 7.13 and 7.14: no decision logged in the range is one that prompt 3.1 or plan 4.3 items 5-6 reserve. B7 is the owner's (7.14). The Artifact was published on the owner's own words (16:34 entry). The three record fields were checked against I6, I9, C5 and C7 by plan review 009. Size exceptions and P0-W5-T3 change no ruling, 5.6 decision, 5.7 choice or dependency.
> 5. **No STATUS row deleted: holds.** The 17 removed lines of `git diff 367f59a 5370aa0 -- docs/STATUS.md` are all rows or paragraphs changed in place: section 1 fields, three 3.1 rows, the count line, P0-O1, the rust-transition branch row, the P0-W4 wave row, CQ-13, CQ-18, the 7.8 heading and intro, PD-005 and the section 10 row of P0-W3-T4.
> 6. **Commit kinds: hold, with the 3c020d2 title note above.**
>    - 70b6fa7: STATUS only.
>    - Six review commits: one card's Review notes plus STATUS.
>    - Plan-review notes (77c5ae3, fc6a2e8, 126afdf, 006f1de, e119ce3, 3c6f87c, 5c21c22): `docs/tasks/plan-review-nnn.md`, sometimes with STATUS (prompt 4, "Other review notes").
>    - STATUS-only commits: 74a19fe, 75089fc, 7f9e909, 676b7e3, 1bfe5d5, cb89ffa, b92835c, a82a291 and 207cbc7.
>    - R: STATUS and docs/14.
> 7. **The new record fields: hold.**
>    - Code at R (`core/models.py`:152-155 and :202; `psutil_provider.py` `_stamp_clock`:140-146; `sampler.py`:54-57 and :104; `raw.py`:116-119) matches plan entry P0-W4-T1 at `docs/PLAN.md`:409 on every point:
>      - `started_per_s` is int or None; None means every first sighting counts as older.
>      - `started_origin_s` is 0 on Linux. On Windows it is taken from `taken_at` and `monotonic`.
>      - `SampleBatch.boot_id` is copied by the sampler and kept in `meta`.
>    - The plan sentences at :465 (P0-W6-T2), :652 (P2-W2-T1) and :694 (P2-W3-T1) agree with that code.
>    - Cards:
>      - P0-W5-T2's card cites nothing this wave changed.
>      - P0-W5-T1's card holds, with stale line references only. "`rules.py:265`" is now :268, because P0-W4-T1 added 3 lines. "`tests/test_attribution.py:109-122`" for the xfail is now :206; it was already wrong at B (:173). `raw.py:44-48` is unchanged.
>      - These are for the writer of `plan/p0-w5-cards`, not defects of this record.
>
> **What I ran, and what I did not:**
> - I ran only `git log`, `show`, `diff`, `grep`, `merge-base`, `cat-file` and `ls-remote`, plus `gh run view` for runs 46673199381, 46678755076, 46681090460 and 46681238111.
> - The review hook refused `uv`, shell loops, `$(…)` and `git worktree list`. So I did not run the seven checks myself; the counts rest on the CI logs.
> - One CI log is saved as `/tmp/claude-1000/-code-submeter-pc-monitor-submeter-pc-monitor-extract/e30c85d1-93b4-43e1-8c9b-a29f17355ddf/scratchpad/rec-w4-i.log`, together with copies of STATUS, the prompt and the plan at R.
> - I changed no file in the repository, committed nothing and pushed nothing. My working copy (`/code/submeter-pc-monitor/submeter-pc-monitor-extract/.claude/worktrees/agent-a324b31b3fcfa43e3`) is at 5370aa0 and `git status --porcelain` prints nothing. I did not touch the lead's checkout.
