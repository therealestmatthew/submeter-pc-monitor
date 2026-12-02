# Plan review 012: the fields P0-W5-T1 added beyond its plan entry (RQ-47)

The change: branch `plan/rq-44-cpu-unavailable`, the file `docs/PLAN.md` (two lines of the entry of P0-W5-T1 in section 3.4), written by the plan writer (agent aa0374ca53f44d90f). The same writer was asked to place RQ-44 in a planned task and found that no single planned task can take it; its proposal is in `docs/STATUS.md` (PD-008) and is not part of this review. The reply is copied word for word.

## Round 1

- Reviewer agent id: aea2f28299b95f09a
- Date: 2026-12-02
- Branch tip read: `9072a73d3c99f6e4ba8cf0885dc5eba37112ee34`
- Verdict: PASS
- Reply (word for word):

> PASS
>
> Plan review 012, round 1. The branch is origin/plan/rq-44-cpu-unavailable at 9072a73d3c99f6e4ba8cf0885dc5eba37112ee34. It has one commit ("Plan: write P0-W5-T1's added record fields into its entry (RQ-47)"), and its merge-base with origin/main is 15cc999. `git diff --stat origin/main...origin/plan/rq-44-cpu-unavailable` gives `docs/PLAN.md | 4 ++--`, which is 2 lines changed: line 432 (Uses/Provides) and line 433 (Work) of P0-W5-T1's entry. The two-dot diff also shows docs/STATUS.md, but only because main moved on to feab6ec after the cut. The branch does not touch STATUS.
>
> 1. **Every changed sentence states the merged code truly: holds.** Each sentence was compared with `git show origin/main:` of these files.
>    - **models.py `WorkloadSample`:** `cpu_s: float` (line 225) and `cpu_missing: int | None = None  # processes with no CPU reading this interval (I16)` (line 239).
>    - **rules.py `_Total.add`:** `if process.cpu_s is None: self.cpu_missing += 1` (lines 249-250). This matches "the count of the workload's processes with no CPU reading in the interval".
>    - **models.py `Bucket`:** `io_missing: int | None = None` (line 280). rollup.py sums it: `self._io_missing += _io_missing(sample)` (line 82), and `merge` does the same (line 176). `memory_min`, `memory_max` and `memory_last` are `int | None`, and `memory_mean` is `float | None` (lines 262-265). rollup.py sets them only from samples that have a growth-unit reading, and `memory_mean=... if self._memory_s else None` (line 115). `merge` uses `min/max(..., default=None)` and `lasts[-1] if lasts else None` (lines 199-202).
>    - **raw.py `workload_raw` (lines 43-48):** `cpu_s REAL NOT NULL`, plus the columns `cpu_missing INTEGER, io_missing INTEGER, memory_missing INTEGER` and the nullable `memory_bytes`, `io_read_bytes`, `io_write_bytes` and total-unit columns.
>    - **top.py line 39:** the header now has `{'read':>12}{'written':>12}`, and `_size` prints "n/a" for None (lines 56-57). At cc55a31^1 the header was `workload source cores memory procs`, so the columns really were added at the build.
>    - **Card docs/tasks/P0-W5-T1.md on main:** its lines 57 and 66 name none of the four additions, so "beyond this entry" is true.
>    - **docs/14 on main:** lines 156-158, 377, 401-402 and 453 say the same as the new sentences.
>    - **Unchanged and still stale:** the phrase "`raw.py:44-48` are NOT NULL" describes the pre-build state. The branch did not change it, so it is not a defect of this branch.
>
> 2. **The change is limited to P0-W5-T1's entry and contradicts no ruling: holds.**
>    - Only lines 432-433 differ. Advances, Owns, Tests first, Gate evidence, Depends on, Size and OS are byte-identical, and no card or other file is touched.
>    - Nothing in plan 5.6 or 5.7, and no gate item, changes.
>    - Read against the rulings:
>      - **I15:** the entry still states the None/partial/full rule. "`WorkloadSample.cpu_s` stays `float` (RQ-44)" records the open case and does not settle it. STATUS 7.8 RQ-44 is "Open ... Before gate P0 the lead has a plan writer find the planned task that takes it".
>      - **I16:** ProcessSample.cpu_s is optional and missing CPU is counted, which is I16's "aggregate() counts the process among members missing CPU". The sampler half is untouched and still awaits placement.
>      - **I9:** SCHEMA_VERSION and the epoch are unchanged, and no epoch is added to WorkloadSample.
>      - **R42, R46 and R61:** the missing counts and optional sums are exactly R42 option (b) and R46 option (a), and R61's text is unchanged.
>      - **R57:** the entry claims nothing about the sampler.
>
> 3. **No later entry is contradicted by the merged code: holds, and the writer is right that none is.** I searched the branch's docs/PLAN.md for WorkloadSample, Bucket, memory_min, memory_max, memory_mean, memory_last, io_read_bytes, io_missing, cpu_missing, memory_missing, cpu_s, NOT NULL, nullable and growth-unit.
>    - **Line 376 (P0-W3-T1, earlier):** it lists the missing counts for I/O, memory and GPU that P0-W3-T1 added, which is true of that task.
>    - **Lines 629, 695 and 714 (P2):** they add gap, awake_s, GPU and children_cpu_s, with nothing about the types of these fields.
>    - **Lines 891-893 (P3-W1-T1):** "one `Bucket` per row ... a nullable column for every catalogue metric" agrees with the nullable gauges.
>    - **Lines 1107, 1176 and 2275:** they read `cpu_s` as a float sum, which agrees with the code as it stands.
>    - No later entry gives any of these fields a non-optional type.
>
> 4. **Nothing more is required by the plan's rules.**
>    - P0-W5-T1 owned `src/submeter/core/models.py`, `tests/builders.py` and `tests/test_models.py` in its wave (plan 4.2 row at line 1481; 3.1 "Records"; C7). Adding fields there was inside its Owns line, so no change request under 4.3 applies. 4.3 item 4's "checked against this plan first" governs requests from tasks that do not own the contract file.
>    - The plan and prompt require a planning-defect row only for an ownership conflict (prompt 6.4 and plan 4.1 item 7), a failure caused by two tasks combined (prompt 6.3 step 4), or a size exception (plan 3.1 Size; prompt 411). None applies: the task merged within its estimate and with no conflict. PD-007 was opened for the size exception, and its fields only travelled on that branch.
>    - What plan 3.1 "Uses, Provides" needs, that later cards can read the added records in the entry, is what this branch does.
>    - The RQ-47 row in STATUS 7.8 already records the acceptance with the review's PASS. Pointing that row (or the 3.3 branch row) at this branch once merged is the lead's bookkeeping, not a rule.
>
> 5. **The branch merges without a conflict: holds.** `git merge-tree --write-tree origin/main origin/plan/rq-44-cpu-unavailable` printed `ad54f313ab2f49d321829b8ee4ce5f9997359c60` with exit 0 and listed no conflicts.
>
> I changed no file, made no commit and pushed nothing. I worked only in /code/submeter-pc-monitor/submeter-pc-monitor-extract/.claude/worktrees/agent-aea2f28299b95f09a; the only file written was a copy of the branch's PLAN.md at /tmp/claude-1000/-code-submeter-pc-monitor-submeter-pc-monitor-extract/2d40f986-cca0-4aa7-86c0-502d24a94a79/scratchpad/PLAN.md, for searching.

**After round 1 (2026-12-02 16:12, lead session 7).** Merged at `8f86e58`.
