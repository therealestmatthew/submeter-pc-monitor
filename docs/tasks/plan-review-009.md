# Plan review 009: the correction for planning defect PD-007 (the size of the built task P0-W4-T1, and three record fields)

The change: branch `plan/p0-w4-t1-size`, the files `docs/PLAN.md` and `docs/tasks/P0-W4-T1.md`, written by the plan writer (agent ae0c7820b62dff7ec) after the task was built at 817 changed lines and its first code review returned BLOCKED on size alone (`docs/STATUS.md` section 9, PD-007). Each round's reply is copied word for word.

## Round 1

- Reviewer agent id: ad5fbfc224f27d61d
- Date: 2026-12-01
- Branch tip read: `98e105d93d76e0e616eb64aab18f65d817bdda64`
- Verdict: PASS
- Reply (word for word):

> PASS
>
> No defects. The branch (tip 98e105d, one commit, two files) records the size exception for P0-W4-T1 the way plan 3.1's second case asks. The three added record fields contradict no ruling, no decision of plan 5.6 and no choice of 5.7, and the plan now describes them correctly. I accept the exception under PD-007: this is the "plan reviewer has read" that the rule asks for.
>
> **Checklist (plan change or new cards)**
>
> 1. **The size exception.**
>    - **Figures.** `git diff --numstat 367f59a origin/task/P0-W4-T1` sums to 680 added and 137 deleted, 817 in all.
>      - Source and script, per file, all as on the card: `psutil_provider.py` 288, `sampler.py` 85, `models.py` 26, `files.py` 21, `platform_check.py` 19, `raw.py` 9, `rules.py` 7. They add up to 455.
>      - Tests: 7 + 39 + 19 + 28 + 45 + 134 + 29 + 61 = 362.
>      - 15 files change, and each is one of the 15 paths on the Owns line.
>      - CI: `gh run view 46676691279` shows headSha 1984d05 (the last change commit), branch `task/P0-W4-T1`, success, with checks-windows and checks-linux both passing.
>    - **Ceiling.** 850 leaves 33 lines over 817 (about 4%). That is in line with PD-004 (1294 against 1,300), and no builder commit is expected before review 2, so the figure is no higher than it needs to be.
>    - **Is the stated reason true?** Yes.
>      - `git show 1984d05 --stat`: one change commit of 12 files, 383 added and 126 deleted. The test-only commit dfea486 comes before it.
>      - In the provider, the old `with process.oneshot()` block mixed R56's key line (`started=process.create_time()`) with R57's stand-in. It is rewritten as one piece into `_key` (R56) and `_counters` (R57). The new `except _FAILED` branch (R57: no stand-in, the process is only counted) depends on R56's `key`.
>      - In the sampler, the old `_sample` branches become one `_credit`. It holds R57's None baseline beside R56's `_born_since`, and both need the new `snapshot, previous` arguments. R57's cap goes into the same rewritten loop in `ingest`.
>      - Ruling I6 already says that "R57's None handling and cap edit the same delta code".
>    - **Is a split cheap?** No. It would mean building two consistent intermediate states, each with its own failing-test commit and its own review, for no change in behaviour.
>    - **Where the exception is recorded.** The card's Size row (line 13) and the plan entry (`docs/PLAN.md:413`) both name PD-007 and STATUS section 9, give the reason, and give the check-5 figure. Plan 3.1 (line 228) now lists "P0-W4-T1, PD-007" under the second case.
>    - **Prompt 8.1.** The writer is right that it needs no change. Its bullet on a task that grows past size L (prompt line 411) names no task under the second case, only under the first (P0-W2-T1) and the third (P0-W3-T4).
>    - **Lines of `docs/STATUS.md` on origin/main 676b7e3 that the lead must change at merge:**
>      - Line 50, the section 3.1 row of P0-W4-T1: the state cell gains "size exception of PD-007 merged <time> at <commit>; review 2 …". The Size column stays L, as rows 41 and 43 do for PD-001 and PD-004.
>      - Line 107, the branch row `task/P0-W4-T1`: replace "a size exception under PD-007 is being written on `plan/p0-w4-t1-size`" with "merged at <commit>".
>      - Line 117, the branch row `plan/p0-w4-t1-size`: replace "expected; not pushed yet … and, if …, `prompts/02-orchestration-prompt.md`" with: tip `98e105d`; plan review 009 PASS; merged at <commit>; it changed only `docs/PLAN.md` and `docs/tasks/P0-W4-T1.md`; the prompt is unchanged because 8.1's second case names no task.
>      - Line 488, PD-007:
>        - The last cell, "open", becomes the plan reviewer's note: plan review 009, the verdict, the reviewer id, tip `98e105d`, the merge commit.
>        - In the "tasks and paths" cell, "plan 3.1 (Size) and prompt 8.1, which name the tasks kept whole" is not quite true. Prompt 8.1 names no task under this case. Say so, or drop "and prompt 8.1".
>      - Line 9 (Updated), line 17 (Next action) and a new entry in section 7.13 after line 462. The Next action must say that the card of P0-W6-T2 takes its plan entry's new Uses sentence before it is dispatched (see item 3).
>      - Following precedent, also write `docs/tasks/plan-review-009.md`.
>
> 2. **The three fields.** I read `git show origin/task/P0-W4-T1:src/submeter/core/models.py` and the hunks of 1984d05.
>    - **What the code does:**
>      - `Snapshot.started_per_s: int | None = None` and `Snapshot.started_origin_s: float = 0.0`.
>      - `SampleBatch.boot_id: str | None = None`. The sampler sets `boot_id=snapshot.boot_id`, and `RawFile.write` runs `INSERT OR IGNORE INTO meta VALUES ('boot_id', ?)` when it is not None.
>      - The provider's `_stamp_clock` returns `(SC_CLK_TCK, 0.0)` on Linux, `(10_000_000, monotonic - (taken_at + 11_644_473_600))` on Windows, and `(None, 0.0)` elsewhere.
>    - **I6** ("no third field"): holds. I6 forbids a third clock reading on the Snapshot. On Linux the origin is 0 and the interval clock is CLOCK_BOOTTIME itself (`_clocks()`). On Windows the origin is computed from the existing `taken_at` and `monotonic`, so no new clock is read.
>    - **I9:** holds. `SCHEMA_VERSION: Final = 1` is unchanged and no table is added. `boot_id` is a row in the existing `meta`.
>    - **C5:** holds. `boot_id` is on the Snapshot and in `meta`. The batch field only carries it between them, because `RawFile.write` takes a `SampleBatch`, and that is the smallest way. Ruling 5.7's choice is not altered.
>    - **R56:** holds. `ProcessKey.started: int`, `started_per_s` is an int, and the stamps are never converted to floats for storage.
>    - **CQ-11:** holds. On Windows the origin follows the wall clock, as the plan entry and the card say. Before this branch, the card's Work 2 already put the Windows born-in-interval test under CQ-11 ("use the boot clock. On Windows see CQ-11.").
>    - **`AGENTS.md`:** holds. `Record` keeps `extra="forbid", frozen=True`. A process is still keyed by pid plus start time. The new fields are scale constants, not rates, and providers still return cumulative counters.
>    - **Plan wording:** the entry's Provides (`docs/PLAN.md:409`) and the card's lines 64 to 66, 71 and 131 describe all three correctly: the types, None and its effect, the Linux origin 0, the Windows 1601 origin from `taken_at` and `monotonic`, and the batch's role in C5.
>
> 3. **The three sentences in other entries.**
>    - **P0-W6-T2 Uses (`docs/PLAN.md` line in entry 461) and P2-W2-T1 Work (line 652):** true and needed.
>      - Both providers build their own `Snapshot` and drive `Sampler`. `_born_since` returns False when `started_per_s is None`, the default, so `_credit` gives every first sighting 0 CPU and zeroed I/O. A new process loses its first interval of CPU.
>      - Setting `started_per_s` but leaving the origin at 0.0 on Windows would be worse: every first sighting would count as born. That is why "sets both" matters.
>    - **P2-W3-T1 Uses (line 694):** true and needed. The raw writer reads the boot id from `SampleBatch.boot_id`, and P2-W3-T1 compares it.
>    - **Plan entries and cards the writer did not change:** none needs a sentence.
>      - P2-W4-T3's recorder writes `model_dump(mode="json")` of the record (plan 7.3.3), so recorded Snapshots carry both fields, and P2-W6-T4's replay gets them back.
>      - P2-W1-T1 and P2-W2-T2 change the psutil provider that already fills the fields.
>      - P2-W3-T3 and P2-W4-T4 change the sampler but not where `boot_id` is copied. P2-W4-T4 anchors the batch's `taken_at`, not `Snapshot.taken_at`, which the origin uses.
>      - Test snapshots come from `tests/builders.py` `snap`, which sets `started_per_s=1` (this concerns P0-W5-T1 and P0-W6-T1).
>      - P1's run-file and holder stamps use `start_stamp`, not a Snapshot.
>      - Grep of the cards on origin/main (`Snapshot(`, `SampleBatch`, `boot_id`, `start stamp`): no other card builds a Snapshot.
>    - **`docs/tasks/P0-W6-T2.md`:** must be corrected before P0-W6-T2 is dispatched, not before this merge. Its Uses line does not have the plan's new sentence, and its builder reads the card. The probe's P0.9 cost figures would not change, but its attribution would credit new processes 0. The planned re-sizing of P0-W6-T2 before P0-W5 is a natural place for it. Prompt 3.3's card check does not list Uses, so this is not a defect of this branch. Record it in STATUS (see item 1).
>    - **P0-W4-T1's own tests-first row `test_the_boot_id_is_kept_in_the_meta_table` (card line 103) and Work 2 (line 77 on):** both may stand. The built test does write from a Snapshot carrying `boot_id`, through the sampler, and asserts `meta`. Work 2's "boot_id on the Snapshot and in the raw file's meta table" is still true, and lines 71 and 131 now name the batch carrier.
>
> 4. **No other change.** `git diff origin/main...origin/plan/p0-w4-t1-size` touches:
>    - Plan lines 228, 409, 413, 465, 652 and 694.
>    - Card lines 13, 64 to 66, 71 and 131.
>
>    It changes no ruling, gate number, 5.6 decision, 5.7 choice, Owns line, wave or Depends on. Work, the tests-first table, Acceptance and the Review notes of the card are unchanged. No ownership in P0-W4 changes (P0-W4-T1, P0-W4-T2 and P0-W3-T4 have the same Owns as before), and every dependency stays in an earlier wave.
>
> 5. **Merge.**
>    - `git diff --name-only` lists exactly `docs/PLAN.md` and `docs/tasks/P0-W4-T1.md`.
>    - `grep -c -P '\r'` gives 0 for both files.
>    - The merge base is bc8d10f, the "Review P0-W4-T1 round 1" commit, so the branch already has the card's Review notes. `git diff --name-only bc8d10f origin/main` lists neither file.
>    - `git merge-tree --write-tree origin/main origin/plan/p0-w4-t1-size` exits 0 (tree c48272c) with no conflict.
>
> **Advice (not defects)**
>
> - The "713 ignoring whitespace" on the card (line 13) and in PD-007 comes from `git diff -w --diff-algorithm=histogram` (628 added, 85 deleted). Git's default algorithm gives 709 (626 and 83). Either name the algorithm or write 709. Check 5 uses 817, so nothing depends on it.
> - When the lead tells the owner about the Windows known limit of CQ-11, name the born-in-interval side as well. A process born before a forward wall-clock step of more than about 1 s, and first seen after it, counts as older and loses its first interval of CPU.
>
> **What I ran:** `git fetch origin`; `git diff`, `git log`, `git show`, `git diff --numstat` and `--shortstat` (with `-w`, `-b` and each diff algorithm), `git merge-tree`, `git grep`; `gh run view 46676691279`; grep and python3 -I searches over copies of PLAN.md, STATUS.md, the rulings and the prompt in /tmp/claude-1000/-code-submeter-pc-monitor-submeter-pc-monitor-extract/e30c85d1-93b4-43e1-8c9b-a29f17355ddf/scratchpad. I made no commit or push and changed no file in the repository or the lead's checkout.
