# Record review of wave P0-W2

Range: B `37fe97b5028cbc13adfaba79bd1daf6b26df9b26` to the record `af527f6` (`Record P0-W2`) and its corrections. Each reply is copied word for word. "Branch tip read" below is the record commit the reviewer read.

**Outcome: no reviewer returned PASS. The record was pushed on the owner's decision after two rounds of CHANGES.** Prompt 5.7 step 4 gives a record review two rounds. Every defect in both rounds (seven, then four) is in the lead's bookkeeping in `docs/STATUS.md`; both reviewers confirmed the four merges, the two plan merges, `docs/14-baseline-modules.md` and the kinds of the lead's commits. The lead corrected the seven in `91ada45` and the four in `fbe7add`, and then asked the owner with the question tool on 2026-11-28 15:58, telling them that no reviewer had read the last four corrections. The owner chose: "Push it now (Recommended)", described there as: "Push the corrected record to GitHub on your word, with a note in the file that it went up after two review rounds without a pass. The next wave's review reads the same file again anyway. Then I end this session." So `fbe7add` has been read by no reviewer.

## Round 1

- Reviewer agent id: ae5aba95c6c5d6f88
- Date: 2026-11-28
- Branch tip read: `af527f6`
- Verdict: CHANGES
- Reply (word for word):

> CHANGES
>
> 1. `docs/STATUS.md:44`, `:77`, `:413`: P0-W2-T3's round 2 dispatch is recorded as 2026-11-28 10:15. That is when the lead wrote it down, not when the builder was started. The round 2 report `200c102` says "Timings: round 2 start 14:57:09 UTC", which is 09:57:09 local. Review commit `753138b` (round 1, CHANGES) is dated 09:56:47 -0500, and the commit "Record the round 2 dispatch of P0-W2-T3" (`f5a54ab`) is dated 10:15:46. A builder cannot start before it is dispatched, and section 14 says times come from the clock, not estimated. P0-W1's record was corrected the same way: its rows use "the builder's own round 2 start".
> 2. `docs/STATUS.md:60-61` (section 3.1, the owner-task rows) still say "Blocked by … PD-003 (section 9): no owner evidence is committed until the plan says which machine it comes from". PD-003 was merged at `6d376d5`. The Next action (`:17`) now tells the owner to run P0-O1 on the personal PC and push its evidence on `owner/P0-O1`, so the two contradict each other. The other cells were also not updated to the corrected plan:
>    - `docs/PLAN.md:481` gives P0-O1 "Depends on: P0-W1-T2; the work PC run also on P0-W3-T4 … Time: about 45 minutes on each of the two machines". Row 60 gives "P0-W1-T2" and "about 45 min".
>    - `docs/PLAN.md:2319` gives P0-O2 "about 2 hours plus step 4, at G0, on each of the two machines". Row 61 gives "about 2 h".
> 3. `docs/STATUS.md:392`: the "correction" cell of PD-003 still begins "Not corrected yet. To be written by the plan writer …", while the last cell of the same row says "Merged at `6d376d5` on 2026-11-28 15:26". The record leaves the old text in place without striking it through or replacing it.
> 4. `docs/STATUS.md:55-63`: the unplanned task P0-W3-T4 is in section 10 (`:399`) but has no row in section 3.1. Line 63 says: "Unplanned tasks (prompt 5.2 step 3, 8.5) get a row here too when they are added, and their own row in section 10." Line 56 still counts only "15 builder tasks".
> 5. `docs/STATUS.md:411` (section 11, P0-W2-T1, "CI minutes"): only the branch run 46156283272 on `41b4d5a` is recorded. Prompt 5.7 step 1 asks for each task's CI run time, and the other three rows give the run on their merge commit. The run on the merge exists: `gh run list --branch main` shows `46159006747 e7bca14 success 2026-11-28T15:16:39Z`.
> 6. `docs/STATUS.md:300-302`: rows RQ-08 to RQ-18 from P0-W2 were added under the heading "7.8 Points from the P0-W1 task reports". The text above them still says "Neither report holds a change request, and both say "docs/14: none", so `docs/14-baseline-modules.md` is unchanged by this wave". That is false for P0-W2: the reports `74a0315` and `200c102` both carry docs/14 lines, and R changes `docs/14`.
> 7. `docs/STATUS.md:205`: the section still says "New card questions take the next number, from CQ-12". This record adds CQ-13 to CQ-17, so the next free number is CQ-18. If CQ-12 were used now, the ids would be out of order, which section 14 forbids ("numbered in order and never reused"). `docs/tasks/plan-review-002.md:49` already noted that CQ-12 was skipped.
>
> Checklist (record review, range 37fe97b..af527f6):
>
> - **Changed paths of each merge are on its card's Owns line** (`git diff --name-only <merge>^1 <merge>`):
>   - P0-W2-T1, `e7bca14`: 19 paths, all on `docs/tasks/P0-W2-T1.md:28-48`. With `--name-status` the renames are `test_settings.py→test_config.py` and `test_collector.py→test_psutil_provider.py`; both pairs are owned. `test_baseline.py`, `test_analysis.py` and `test_store.py` are deleted, as CQ-05 says.
>   - P0-W2-T2, `5b34f5c`: `scripts/probes/job_object.py` and `tests/test_probe_job_object.py`, exactly its Owns line.
>   - P0-W2-T3, `1f16387`: `cli.py`, the 6 files of the `cli/` package and `tests/test_cli_registry.py`, exactly its Owns line.
>   - P0-W2-T4, `782e8f4`: `ci.yml`, the two scripts and the test, exactly its Owns line. Two CI steps instead of one is RQ-15, which the reviewer passed.
> - **Each task merged only after a PASS in its card, merged at the tip that was reviewed:**
>
>   | Task | PASS commit | PASS time | Merge time | Tip reviewed and merged |
>   | --- | --- | --- | --- | --- |
>   | P0-W2-T1 | `a7e95a1` | 09:54 | 10:16 | `74a0315` |
>   | P0-W2-T2 | `758a108` (round 2) | 15:23:58 | 15:24:15 | `6e2a250` |
>   | P0-W2-T3 | `128828d` (round 2) | 11:09 | 15:24:53 | `200c102` |
>   | P0-W2-T4 | `ad4c8f0` | 09:54 | 15:25:38 | `5419ecf` |
>
>   Each tip equals the second parent of its merge and `git ls-remote origin`. The merges ran in ascending task order.
> - **The two plan merges touched only what their reviews read:**
>   - `7c995f6` changed `docs/PLAN.md` and `docs/tasks/P0-W2-T2.md`. `git diff 14d7ec1 7c995f6` on those files is empty, and `14d7ec1` is the tip passed in `plan-review-003.md:9`.
>   - `6d376d5` changed `docs/PLAN.md`, `P0-O1.md`, `P0-O2.md` and the prompt, as in `plan-review-002.md:28`. Against the passed tip `371ab58` (round 3, `:125-126`) the only difference is the 2 lines of PD-004 already merged in `PLAN.md`.
> - **docs/14:** R is the only commit in the range that touches `docs/14`. Every hunk matches a "docs/14" line of the T1 report (`74a0315`: test-files entry, `builders.py` entry, the line 80 path, the `test_layers` bullet) or the T3 report (`200c102`: table row, the 7 "Imported by" links, the `cli/` section, Provides, Imports). Nothing else changed. T2 and T4 say "none". The test count is RQ-14, already known.
> - **Agent ids, rounds, verdicts and times in STATUS:**
>   - Builder and reviewer ids, round counts, verdict times and merge shas in 3.1 match the cards' Review notes and the commits.
>   - 3.2 worktree paths match the "Working copy" line of each report.
>   - Section 11 times match the reports' UTC times at -5 h.
>   - The CI runs I checked with `gh run view` match: 46154045727→`37fe97b`, 46186259459→`5b34f5c`, 46186315496→`1f16387`, 46186378301→`782e8f4` (checks-linux 24 s, checks-windows 34 s), 46156283272→`41b4d5a`, all successful.
>   - Exceptions are defects 1 and 5.
> - **Sections 1, 3.3, 4, 7.3, 7.8, 9, 10, 12 and the Next action:**
>   - 3.3 matches `git ls-remote origin` (11 refs, every one listed with its tip).
>   - The section 4 row for P0-W2 matches B, `2c89335`, I and its CI run.
>   - CQ-13 to CQ-17 match `docs/tasks/P0-O1.md:117-119` and `P0-O2.md:117-120`.
>   - RQ-08 to RQ-18 match the four reports (`74a0315`, `6e2a250`, `200c102`, `5419ecf`).
>   - PD-004 matches `plan-review-003.md`; its reviewer is `abe17aff391661550`.
>   - The skip lines in section 12 (`test_probe_job_object.py:143`, `test_growth.py:74`, `test_files.py:157`) are the decorator lines, as at B.
>   - Section 10's Owns line does not collide with P0-W3-T1 to T3.
>   - Exceptions are defects 2, 3, 4, 6 and 7.
> - **No row deleted:** every `-` line in `git diff 37fe97b af527f6 -- docs/STATUS.md` (12 lines) is a row changed in place: section 1 fields, the four P0-W2 task rows, the P0-W2 wave row, PD-003 and the section 10 format line.
> - **Change requests:** all four reports say "Change requests: none", and section 8 says "None".
> - **Every lead commit in the range is a kind prompt section 4 allows:**
>   - `2c89335` (Dispatch) changes STATUS only.
>   - `6e986f5`, `f5a54ab`, `d8252a6`, `aea4670`, `359f431`, `31e218d`, `8c9d2ea` and `d762a2c` change STATUS alone.
>   - The seven `Review … round n` commits (`ad4c8f0`, `a7e95a1`, `753138b`, `128828d`, `77433cd`, `0ad14fe`, `758a108`) change STATUS and that card only. Every card hunk is below its `## Review notes` heading (line 96 in T4's card, 104 in T2's and T3's, 122 in T1's, at the commit concerned).
>   - The plan-review notes `e52dc2f`, `e800807` and `b5418db` change `plan-review-nnn.md` only, and `d1571fa` changes it plus STATUS. The section 4 table gives these files to the lead, and P0-W1's record review accepted them on the same reading.
>   - R changes STATUS and `docs/14` only.
> - **Nothing committed or pushed:** I only ran read-only `git` and `gh run` commands in my own worktree, `/code/submeter-pc-monitor/submeter-pc-monitor-extract/.claude/worktrees/agent-ae5aba95c6c5d6f88`. I could not confirm that the builders' worktrees were removed, because a hook blocks `git worktree list` for checkers.

## Round 2

- Reviewer agent id: ab96e939dd3fa9adf
- Date: 2026-11-28
- Branch tip read: `91ada45`
- Verdict: CHANGES
- Reply (word for word):

> CHANGES
>
> None of the four defects below is in the merges, `docs/14` or the seven corrections. All are in `docs/STATUS.md` at `91ada45`.
>
> 1. **`docs/STATUS.md:394` (section 9, PD-004) swaps two sizes.** It says "the probes still to be built (P0-W5-T2, P0-W6-T2) are sized L and S". The plan gives them the other way round:
>    - `docs/PLAN.md:446` (P0-W5-T2): "**Size:** S".
>    - `docs/PLAN.md:469` (P0-W6-T2): "**Size:** L".
>    - The file's own section 3.1 agrees with the plan: `:53` gives P0-W5-T2 as `S` and `:55` gives P0-W6-T2 as `L`.
>    - The text came in with `0ad14fe`, inside the range. It should read "sized S and L". This matters because PD-004 says the lead will "take up" re-sizing both probes before P0-W5.
>
> 2. **`docs/STATUS.md:417` (section 11 note) gives an estimated time.** It says "P0-W2-T2's first reviewer took from about 11:2x to 15:07 to return". Section 14 (`:462`) says times are "taken from the clock (`date`), never estimated", and "11:2x" is not a time at all. The clock gives a firm lower bound:
>    - `git log -1 --format='%h %ad' --date=iso 6e2a250` printed `6e2a250 2026-11-28 11:23:26 -0500`.
>    - The reviewer reads that report, so it started at 11:23 or later.
>    - The same row at `:413` gives "report `6e2a250`, after 11:05". That comes from the builder's "after 16:05Z", although the commit's own time, 11:23, is known.
>
> 3. **`docs/STATUS.md:49` (section 3.1, new row P0-W3-T4) uses a state the file does not define.** The state is "waiting for its card". Line 36 lists the only states: `not started`, `held` (blocked by a decision, section 6), `dispatched`, `review 1`, `round 2`, `review 2`, `escalated`, `passed`, `merged`, `blocked` (waiting on the owner). A missing card is not a decision under section 6 and does not wait on the owner, so the fitting state is `not started`. The "Blocked by" cell, "its card: not yet written or reviewed", already says why.
>
> 4. **`docs/STATUS.md:9` (section 1, "Updated") was not updated by the correction commit.** It still reads "2026-11-28 15:30", which is the time of `af527f6` (`15:30:22 -0500`). The correction `91ada45` is dated `15:48:57 -0500`, and section 1 does not mention it. `git diff af527f6 91ada45 -- docs/STATUS.md` has no hunk in section 1. Section 14 (`:459`) says: "Section 1 is updated last in every commit". The pilot's third record reviewer counted a stale "last updated" line as a defect, and section 7.11 (`:360`) records it as one.
>
> Checklist (record review round 2, range `37fe97b..91ada45`):
>
> **1. Round 1's seven defects (each answered, and answered correctly):**
> - **Defect 1 (round 2 dispatch time): answered.**
>   - `:44`, `:78` and `:414` now give 09:57, "the builder's own round 2 start, 09:57:09", and keep the 10:15 note.
>   - `git log -1 --format=%B 200c102` says "round 2 start 14:57:09 UTC", which is 09:57:09 at UTC−5.
>   - It is after `753138b` (round 1 CHANGES, 09:56:47) and before `f5a54ab` (10:15:46).
>   - The other round 2 times also match the report: the restore push at 15:16:18Z is 10:16 (`a0151e4` is dated 10:16:16), the last change push at 15:58:26Z is 10:58, and uv sync took 0.03 s.
> - **Defect 2 (owner-task rows): answered.**
>   - `:61` gives "P0-W1-T2; the work PC run also P0-W3-T4" and "about 45 min on each of the two machines", matching `PLAN.md:481`. The "Blocked by" cell no longer cites PD-003 as a blocker.
>   - `:62` gives "about 2 h plus the check run, on each of the two machines". That matches `PLAN.md:2319` ("about 2 hours plus step 4 … on each of the two machines") and `:490`.
>   - Both rows now agree with the Next action at `:17`.
> - **Defect 3 (PD-003 "Not corrected yet"): answered.** `:393` strikes the old text through and points to `6d376d5` in the last cell.
> - **Defect 4 (no section 3.1 row for P0-W3-T4): answered.**
>   - The row at `:49` is added, and its Depends on (P0-W1-T2) is in an earlier wave.
>   - `:57` now counts "15 planned … which makes 16". I recounted: S = W1-T1, W2-T4, W3-T2, W3-T3, W5-T2; M = W1-T2, W2-T2, W2-T3, W4-T2, W6-T1; L = W2-T1, W3-T1, W4-T1, W5-T1, W6-T2. That is 5, 5 and 5.
>   - The row's state is defect 3 above.
> - **Defect 5 (no CI run on the T1 merge): answered.**
>   - `:412` gives "run 46159006747 on `e7bca14`: success".
>   - `gh run view 46159006747` printed headSha `e7bca1407c52…`, branch `main`, conclusion `success`, with both jobs `success` (checks-linux 15:16:42–15:17:08Z, checks-windows 15:16:42–15:17:26Z).
> - **Defect 6 (section 7.8 text): answered.** The heading at `:301` and the text at `:303` now separate P0-W1 from P0-W2. The text names the T1 and T3 docs/14 lines and the `Record P0-W2` commit. `git log 37fe97b..91ada45 -- docs/14-baseline-modules.md` shows only `af527f6`.
> - **Defect 7 (next CQ number): answered.** `:206` says "from CQ-18". There is no CQ-12 row, and CQ-13 to CQ-17 are at `:221-225`.
>
> **2. Did the correction add a contradiction or delete a row?**
> - `git diff af527f6 91ada45 --stat` shows only `docs/STATUS.md` (23 lines) and `docs/tasks/P0-W2-record-review.md`.
> - Every `-` line in the STATUS diff is a row changed in place: the T3 rows in 3.1, 3.2 and 11, the count line, P0-O1, P0-O2, the 7.3 intro, the 7.8 heading and text, PD-003, and T1 in section 11. One row is added (P0-W3-T4). No row is deleted.
> - The only new inconsistencies are defects 3 and 4.
>
> **3. Whole-file read and spot-checks:**
> - **3.1:** the reviewer ids, dates and verdicts in the four cards' Review notes (`P0-W2-T1.md:126-128`, `T2.md:108-110` and `166-168`, `T3.md:108-110` and `149-151`, `T4.md:100-102`) match `:42-45`. The merge times are the merge commit plus about 23 s of merge checks (`782e8f4` 15:25:38 is given as 15:26; `1f16387` 15:24:53 as 15:25; `5b34f5c` 15:24:15 as 15:24), which is consistent.
> - **3.3:** `git ls-remote origin` lists 11 refs, and every tip matches `:88-97`. `main` is at `6d376d5`.
> - **4:** `gh run view 46186378301` gives headSha `782e8f4…`, success, checks-linux 20:26:10–20:26:34Z (24 s) and checks-windows 20:26:10–20:26:44Z (34 s), matching `:104`. The R cell and the Record review cell were not judged, as you briefed.
> - **7.3 and 7.8:** unchanged apart from defects 6 and 7. The RQ rows were spot-checked against the reports `5419ecf` (RQ-15 to RQ-18) and `6e2a250` (RQ-11, RQ-12); they agree.
> - **9:** PD-003 is correct after the fix. PD-004 has defect 1.
> - **10:** the P0-W3-T4 row agrees with `PLAN.md:230` and `:1965`, and no Owns path collides with P0-W3-T1 to T3.
> - **11:** the times for T1, T2, T3 and T4 match the reports at UTC−5, except defect 2.
> - **12:** at R, `test_probe_job_object.py:143` is the `skipif` line, `test_files.py:157` is the `skipif` line, and `test_growth.py:74` is `@pytest.mark.usefixtures("london")`, whose fixture skips at `:62`. That is the same kind of line as at B (`37fe97b:tests/test_analysis.py:39`).
> - **1:** the Next action agrees with 3.1, 7.3, 9 and 10. The "Updated" field is defect 4.
> - **docs/14:** no further change in `91ada45`.
> - **Lead's commit kinds:** `91ada45` changes STATUS and `docs/tasks/P0-W2-record-review.md`. The prompt's section 4 table (`prompts/02-orchestration-prompt.md:223`) assigns that file to the lead, and `:317` allows a correction plus a second round.
>
> **4. Nothing changed, committed or pushed.** I ran only read-only `git`, `grep` and `gh run view` in `/code/submeter-pc-monitor/submeter-pc-monitor-extract/.claude/worktrees/agent-ab96e939dd3fa9adf`. A hook refused one `git log` command whose arguments named several commits ("a checker only reads CI runs"), so I read the cards' Review notes with `grep` instead.
