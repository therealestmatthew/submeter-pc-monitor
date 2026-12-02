# Record review of the inserted wave P0-W6a

Range: B `6e94aec84779f1a522c80ff400104699379bbdce` to the record `97e13b0` (`Record P0-W6a`). Each reply is copied word for word. "Branch tip read" below is the record commit the reviewer read. The record is not pushed until the review ends (prompt 5.7 steps 3 to 5).

## Round 1

- Reviewer agent id: ae7e32ce5cbfed125
- Date: 2026-12-02
- Branch tip read: `97e13b04a79adb393b366bf250c5927ceff29b1e`
- Verdict: CHANGES
- Reply (word for word):

> CHANGES
>
> - docs/STATUS.md:17 (section 1, Next action). The steps run in the wrong order. They are: check the entry conditions, which the row itself says includes "P0-O1 not yet run on either PC"; then "push the gate commit as `gate/P0`"; then start the test runner; and only then "ask the owner to run P0-O1 … and P0-O2". That would push G0 while the gate's entry condition is still unmet.
>   - Plan 6.2, Entry (docs/PLAN.md:2046): "every owner task of the phase has committed its evidence from the personal PC, with the work PC's words recorded where the task runs there …, or is the phase's last owner task, which runs at the gate commit (step 4)".
>   - Prompt 7 step 1 says the same: "every owner task done or the last one due at the gate commit".
>   - P0's last owner task is P0-O2 (plan 6.2 step 5, line 2141: "P0-O2, P1-O1, …"). So the exception does not cover P0-O1.
>   - What has to happen before G0 is named:
>     1. P0-O1 runs on the personal PC at `e17cd5b` (the P0-W1 integration commit, plan 6.4 and P0.2(a)) by step1-procedure.md.
>     2. Its `owner/P0-O1` branch is read by a code reviewer and merged on its own folder (prompt 6.5; plan 6.2 step 5, "merged the same way when each finished").
>     3. The work PC run at `e6b2791` is recorded word by word, with that commit, in the table "Work PC results by word" of STATUS section 5 (plan 6.2 step 4; 6.4 Procedure).
>     4. The owner's open point on the administrator account (7.16 item 3; RQ-58) is settled before P0-O1's evidence is judged.
>     5. Only then is the gate commit pushed. B4 ("decided by P0-O1", section 6) depends on that run as well.
>   - Evidence: `git ls-remote origin` shows no `owner/` branch. `git ls-tree --name-only 97e13b0 docs/review/ground-windows/` lists only probes-procedure.md and step1-procedure.md, so there is no `step1/` folder. `grep -n 'Work PC results by word' docs/STATUS.md` finds no section 5 table.
>   - The other entry claims in the row are true: every builder task is merged and recorded (15 planned and 5 unplanned); CR-001 and CR-002 are merged and none is open; P0-O2 is due at G0. The 7.13 entry at 18:00 ("first checks the gate's entry conditions … then names the gate commit") is consistent once line 17 is corrected.
>
> Checklist (record commit after a wave, range 6e94aec..97e13b0)
>
> 1. Merges inside Owns: pass.
>    - `git diff --name-only 7633e8d 977bf63` gives the 16 paths of P0-W6a-T1.md:28-43, exactly.
>    - `git diff --name-only 977bf63 c460c2e` gives `scripts/probes/owner_summary.py` and `tests/test_probe_owner_summary.py` (T2 Owns).
>    - `git diff --name-only c460c2e 2f8a241` gives `docs/review/ground-windows/probes-procedure.md` and `tests/test_probe_procedure.py` (T3 Owns).
> 2. Merge parents: pass.
>    - 977bf63^2 = dbcd49b. The T1 reviewer read 0f3c69a plus the empty report dbcd49b.
>    - c460c2e^2 = 41fa114, which the T2 reviewer read.
>    - 2f8a241^2 = aafa306, which the T3 reviewer read.
>    - First parents: 977bf63^1 = 7633e8d, the T1 PASS. c460c2e^1 = 977bf63, which descends from c17ed2f (T2 PASS). 2f8a241^1 = c460c2e, which descends from ad69ca0 (T3 PASS).
>    - The three report commits change no file (`git show --stat`).
> 3. Other commits in the range: pass. No plan merge.
>    - 7fde618, 32a03cf and 34fe249 change docs/STATUS.md only.
>    - ad69ca0, c17ed2f and 7633e8d change docs/STATUS.md plus only that card's Review notes. Their hunks start at T3:157, T2:166 and T1:175, all under the "## Review notes" headings at T3:153, T2:162 and T1:171.
>    - R changes docs/14 and docs/STATUS.md.
> 4. docs/14: pass.
>    - `git diff --name-only 6e94aec 2f8a241 -- docs/14-baseline-modules.md` is empty, so docs/14 changes only in R.
>    - Every docs/14 line of dbcd49b is applied word for word: the models, sampler, rules, rollup and cli headers, the ProcessSample, WorkloadSample and Bucket lines, both sampler lines, the CQ-24 aggregate line after line 323, the raw replacement and the rollup line (`grep -c -F` gives 1). aafa306's bullet is line 477, after the test_probe_bulk bullet. 41fa114 says "none".
>    - No report line was left out or changed in fact. The only rewording is T1's parenthetical, turned into the sentence at the end of line 378. RQ-66 lists it, and it is true: raw.py:43 uses `CREATE TABLE IF NOT EXISTS`.
> 5. RQ-66: pass.
>    - `wc -l` at R: models 307, sampler 175, rules 343, rollup 246, raw 368 (unchanged), cli/*.py total 296 in 6 files. These match the table rows 62, 69, 70, 73 and 76.
>    - The test sentence (line 80) matches CI run 46990010172 on 2f8a241: "collected 327 items" on both runners; checks-linux "323 passed, 4 skipped"; checks-windows "324 passed, 3 skipped". The skips named match the log.
> 6. CI: pass.
>    - 46984119871: headSha 6e94aec, success, 296/3 on Windows and 295/4 on Linux.
>    - 46989800301: 977bf63, success, 306/3 and 305/4.
>    - 46989906146: c460c2e, success, 317/3 and 316/4.
>    - 46990010172: 2f8a241, success; checks-linux 22:57:10 to 22:57:28 (18 s), checks-windows 22:57:11 to 22:59:00 (109 s), as section 4 says.
> 7. Section 3.1: pass.
>    - Builder ids match the report working copies (aea47dc9e7fe7b61e, af3f0cd7ddfaf9080, aa1d0839732ad0990).
>    - Reviewer ids match the Review notes (a61169d5253d8144d, a2ebed510ff0d91f2, afcd148136c5233f4).
>    - Rounds 1, verdicts PASS at 17:54, 17:37 and 17:34, merge shas as above.
>    - Line counts 485, 670 and 575 match the reports and reviews.
>    - Merge times 17:55, 17:56 and 17:57 match the merge commit dates (17:55:04, 17:55:47, 17:56:28) plus the 33 to 36 s of checks.
> 8. Section 3.2: pass as far as I can check. All three dispatch rows are present with B 6e94aec and the worktree paths from the reports. The T1 worktree is recorded as not removed because it is locked, and T2 and T3 as removed. My hook refuses `git worktree list`, so I could not confirm the lock or the removals myself. The record claims nothing beyond "not removed" and the reason.
> 9. Section 3.3: pass. All 35 branches `git ls-remote origin` lists have a row, and every recorded tip matches: the 22 task/ rows, including W6a-T1 to T3 at dbcd49b, 41fa114 and aafa306, and the 13 plan/ rows. One note outside the range, not counted as a defect: the state cells of `plan/p0-w6a-cards` (line 132) and `plan/p0-w5-cards` (line 142) still start "open" and "not merged" without strike-through, although each goes on to give its merge sha. R did not touch either row; both are older than B.
> 10. Section 4: pass.
>     - P0-W6's "CI on R" cell: run 46984119871 on 6e94aec, which descends from `Record P0-W6` and from its review note c30cace. The counts are right.
>     - P0-W6a row: B, dispatch 7fde618, I 2f8a241 and its CI are all right.
> 11. Section 7.8: pass.
>     - RQ-61 matches dbcd49b's "Notes on choices" and the T1 review. RQ-62 matches dbcd49b's CI line. RQ-63 matches 41fa114. RQ-64 matches aafa306 and the T3 review's planted-fault note. RQ-65 is visible in `git log --oneline`. RQ-66 is as in item 5.
>     - The opening paragraph's P0-W6a sentence is right.
> 12. Owner-reserved decisions: none taken.
>     - RQ-61: both edge cases apply CQ-25's rule as written on the card (P0-W6a-T1.md:168: "a null in any row still makes the share unavailable"; a partial sum is marked). P0.5 has no pass threshold. No ruling, gate number, 5.6 decision or 5.7 choice changes.
>     - RQ-63: a line the screen cannot read gives "unavailable", never a pass. The card's own probe-1 row (P0-W6a-T2.md:78) already lists "a B1: line holding none of the three decisions". This follows CQ-28 and CQ-30 and the AGENTS.md "unavailable" rule, and it hides no stop: "fires" is still read first.
> 13. Section 7.13 from 17:23: pass. The 17:23 entry is right. In the 18:00 entry the merge shas, "no conflict, escalation or red check" and "15 planned and 5 unplanned" are correct.
> 14. Section 10: pass. All three rows are marked "built, review 1 PASS, merged at" 977bf63, c460c2e and 2f8a241. Their Owns lines match the cards.
> 15. Section 11: pass. The three rows and the paragraph agree with the reports converted from UTC to local time (UTC minus 5) and with the commit dates.
>     - T1: start 17:23:33; test-only aad44d1 at 17:27:12; last change 0f3c69a at 17:31:52; report 17:42:38.
>     - T2: start 17:23:34; 7992904 at 17:28:47; fa23a72 at 17:31:28; report 17:33:48.
>     - T3: start 17:23:33; c7bb24c at 17:25:44; 6b0cc57 at 17:27:09; report 17:29:58.
>     - The paragraph's figures hold: reports 7, 11 and 19 minutes after dispatch; reviews 3 to 11 minutes; 34 minutes from dispatch to the last merge.
> 16. Section 12: pass. The skips in run 46990010172 are exactly the four on Linux and three on Windows that it lists. `tests\test_attribution.py` moved from line 104 (run 46984119871) to 116. `git grep xfail 97e13b0 -- tests` finds nothing.
> 17. No row deleted (section 14): pass. Over the range, every removed STATUS line is replaced by a line with the same key (Updated, Wave, Base commit B, Next action, the three 3.1 rows, the P0-W6 and P0-W6a rows of section 4, and the 7.8 heading and paragraph), and every earlier entry is kept in the cell.
> 18. Gate entry (section 1, Next action): fails. This is the defect above.
>
> I changed no file, committed nothing and pushed nothing. My working copy (/code/submeter-pc-monitor/submeter-pc-monitor-extract/.claude/worktrees/agent-ae7e32ce5cbfed125) is clean at 97e13b0.

**After round 1 (2026-12-02 18:07, lead session 7).** The defect is corrected in `docs/STATUS.md` by the commit `Correct the record of P0-W6a after its review's round 1`: section 1's next action now says the gate is not entered, lists the reviewer's five steps in order (P0-O1 on the personal PC and its branch; the work PC's words; the review and merge of `owner/P0-O1`; the administrator-account point; only then the gate commit), and the Wave field and the decision log say the same. The two stale State cells of section 3.3 (`plan/p0-w5-cards`, `plan/p0-w6a-cards`) are struck through.
