# Plan review 007: the correction for planning defect PD-006 (the GPU field in the card and plan entry of P0-W4-T1)

The change: branch `plan/p0-w4-t1-gpu-field`, the files `docs/PLAN.md` and `docs/tasks/P0-W4-T1.md`, written by the plan writer (agent afa85c434017ce9d9) for PD-006 (`docs/STATUS.md` section 9), which the record review of P0-W3 found. Each round's reply is copied word for word.

## Round 1

- Reviewer agent id: a6a5eae73b9882c0e
- Date: 2026-12-01
- Branch tip read: `f9570626c33c6006c556765efbf10ecf207aa8a6`
- Verdict: PASS
- Reply (word for word):

> PASS
>
> Plan review 007, round 1. Branch `origin/plan/p0-w4-t1-gpu-field` at `f9570626c33c6006c556765efbf10ecf207aa8a6` against `origin/main` at `79777df`. It has one commit, `f957062`, whose parent is `c3e79d8`. I found no defects.
>
> Checklist
>
> 1. **The defect is removed. Holds.**
>    - Every place the field name appears at the tip says the sampler leaves the GPU field None or that P5-W2-T2 builds the delta. In PLAN.md that is lines 409, 410, 411 and 1366. In the card it is lines 20, 67, 81, 84, 98, 110 and 124.
>    - I scanned PLAN.md for "copy/copies/copied/carry" within 200 characters of "sampler", "ProcessSample" or "P0-W4-T1". The hits are lines 376, 409, 410, 411, 432, 681, 694, 964 and 1916. Each one either names only the gauges and stamps (System mark, handles, total-unit memory and its read time) or carries the GPU exception.
>    - Line 681 (P2-W2-T4, System mark) and line 964 (P3-W2-T4, total-unit memory) name only copied gauges. Line 619 is unrelated.
>    - In the card, Work 3 (line 81) lists the four fields by name and says it "does not copy `gpu_engine_busy_s`, and it does not set it". No line of the card says "copies the process fields across" without that exception.
>    - All five places PD-006 cites are corrected: PLAN.md 409 and 694; card lines 65, 79 and 95 at main, now 66–67, 81 and 98. The PD-006 entry is at `docs/STATUS.md` line 466 on main.
>
> 2. **Option (b) fits the brief and AGENTS.md. Holds.**
>    - In `models.py` on main, line 100 says `ProcessCounters.gpu_engine_busy_s` is "cumulative busy seconds per engine type". Line 161 says `ProcessSample.gpu_engine_busy_s` is "busy seconds per engine type in this interval", default None. The module docstring says "None means unavailable, never zero". So leaving the field None reports the metric as unavailable, not as zero and not as an estimate.
>    - No provider fills the GPU counter before P5-W1-T2 and P5-W1-T3, so no reading is lost.
>    - I listed every GPU mention in a task before P5 (P0-W3-T1, P0-W4-T1, P0-W5-T1, P2-W3-T1, P2-W4-T3, P2-W6-T4, P3-W1-T1, P3-W2-T2, P4-W1-T2, P4-W2-T2). None needs a non-None value from the sampler:
>      - P0-W5-T1 (line 432) now says its tests plant the value on `ProcessSample`.
>      - P2-W3-T1 (line 694) round-trips "None and a value" (line 696).
>      - P3-W1-T1, P3-W2-T2 and P4-W1-T2 work from workload or synthetic rows.
>      - P4-W2-T2 treats the GPU signal as unavailable when it is absent.
>    - The cross-phase note (line 1916) and row P96 (line 3145) were changed to match.
>    - The real sampler (`sampler.py:91-105` at main) builds every `ProcessSample` field by field. Leaving the field out keeps its default None.
>
> 3. **P5-W2-T2's plan entry (lines 1362–1370). Holds.**
>    - **The entry agrees with itself:**
>      - Owns now lists `programs/collector/loop.py`, `tests/test_collector_program.py`, `collector/sampler.py` and `tests/test_sampler.py`.
>      - Uses names both meanings of the field.
>      - Provides adds the sampler's per-engine delta.
>      - Work names the five rules and says "A reading the system cannot deliver stays None, never 0".
>      - Tests first adds the `tests/test_sampler.py` tests, with a reason each fails before the change.
>    - **Wave P5-W2 Owns lines** (lines 1747–1752):
>      - T1: `report/__init__.py`, `report/render.py`, `tests/test_report.py`
>      - T2: `loop.py`, `test_collector_program.py`, `collector/sampler.py`, `tests/test_sampler.py`
>      - T3: `cli/export.py`, `tests/test_cli_export.py`
>      - T4: `cli/doctor.py`, `tests/test_cli_doctor.py`
>      
>      No path repeats.
>    - **Earlier owners.** Earlier owners of `sampler.py` are P0-W4-T1, P2-W1-T2, P2-W3-T3 and P2-W4-T4 (lines 1595, 1631, 1645, 1653). Earlier owners of `test_sampler.py` add P0-W2-T1 and P0-W6-T1. All are in earlier waves.
>    - **Maps and lists.** The ownership-map rows at 1504 and 1511, the wave list at 1750, the component-07 row at line 250 and wave width at line 1949 (4) all agree with the entry.
>    - **Dependencies.** P5-W2-T2 depends on P5-W1-T2 and P5-W1-T3 (line 1370; dependency table line 1898). Those are the tasks that fill the GPU counter, in the earlier wave P5-W1.
>    - **Size.** M is 100–300 lines under 3.1 (line 228); M plus about 100 lines may reach L. Nothing in 5.3 uses sizes, and 3.1 already re-sizes or splits a task at its card or review. Acceptable.
>    - **The five delta rules left to the card.** Acceptable for a plan entry. The record contract is already fixed in `models.py`: per-interval busy seconds per engine, None for unavailable. Work requires "the interval's seconds", and every path the rules touch is in P5-W2-T2's Owns. (See advice A1.)
>
> 4. **Card `docs/tasks/P0-W4-T1.md` at the tip. Holds.**
>    - **Headings and Owns.** The headings and their order match `TEMPLATE.md`. Owns (lines 28–42) is unchanged and equals plan line 408, 15 paths.
>    - **Provides and Work.** Provides (lines 66–67) and Work 3 (line 81) agree with plan lines 409–410.
>    - **The renamed test (line 98) fails at B.** The four values are missing at B, as `sampler.py:91-105` at main shows. The card says openly that the GPU assertion alone would pass at B. It is pure logic with no system dependency, so it can pass on CI-W and CI-L. The example value `(("3D", 10.0),)` matches the type `ByEngine = tuple[tuple[str, float], ...]`.
>    - **The new grep is a sound check.** `git grep -n 'gpu_engine_busy_s' origin/main -- src/submeter/collector` prints nothing (exit 1), and the folder holds only `__init__.py` and `sampler.py`.
>    - **Other acceptance items.** The rest are commands with expected output.
>    - **Rules and Size.** The new Rules line (124) is consistent. Size L is unchanged.
>    - **The docs/14 sentence.** The sentence Work 6 asks the builder to replace is at `git show origin/main:docs/14-baseline-modules.md` line 160, word for word. The card does not own docs/14, so asking for a report line is the right route.
>
> 5. **No ruling, gate, 5.6 decision or 5.7 choice changes. Holds.**
>    - The changed hunks are at lines 373, 406, 429, 691, 1362, 1501, 1747, 1913, 2507 and 3141. They are in sections 3.4, 3.6, 3.9, 4.2, 4.4 and 5.2 (cross-phase note), the 7.3.1 fixture table (one new row) and the P96 row.
>    - Section 6 is untouched, and so are the 5.6 and 5.7 tables and `docs/review/02-rulings.md`.
>    - P5-W2-T2 still feeds gate item P5.3. P96's tests gain `tests/test_sampler.py` and none is removed.
>
> 6. **Files, line endings and merge. Holds.**
>    - `git diff --name-only origin/main...origin/plan/p0-w4-t1-gpu-field` lists `docs/PLAN.md` and `docs/tasks/P0-W4-T1.md` only.
>    - `git grep -c -P '\r'` on both files at the tip finds nothing (exit 1), and `git diff --check` is clean.
>    - `c3e79d8` is an ancestor of main.
>    - `git log c3e79d8..origin/main -- docs/PLAN.md docs/tasks/P0-W4-T1.md` lists 0 commits. `git diff --name-only c3e79d8 origin/main` lists only:
>      - `docs/14-baseline-modules.md`
>      - `docs/STATUS.md`
>      - `docs/tasks/P0-W3-T4.md`
>      - `docs/tasks/P0-W3-record-review.md`
>      - `docs/tasks/plan-review-005.md`
>      - `docs/tasks/plan-review-006.md`
>    - So the branch merges cleanly. A hook blocked `git merge-tree`, so I did not do a trial merge; this conclusion comes from the file lists.
>
> Advice (not defects)
>
> - **A1. Span of a GPU delta.** When P5-W2-T2's card is written, it should say that a delta covering more than one tick becomes "the interval's seconds" inside `collector/sampler.py`, using the existing fields. P5-W2-T2 does not own `core/models.py`; P5-W1-T1 holds it in P5-W1. If the card writer instead wants to carry the span in a new record field, that has to go into P5-W1-T1 before P5-W1 is dispatched. Otherwise the P3 rollups' GPU percent max and mean (P3-W1-T1, P3-W2-T2) would read a multi-tick delta against one tick's `interval_s`.
> - **A2. P5 GPU providers and cumulative counters.** P5-W2-T2 now takes "cumulative busy seconds" from the providers. The plan entries of P5-W1-T2 (PDH "Engine percentages") and P5-W1-T3 (NVML per-process utilisation, amdgpu `gpu_busy_percent`) do not say that the per-process value they return is a cumulative counter, as AGENTS.md requires. Their cards should say so, or say which sources give only a gauge. This predates this branch.
> - **A3. The acceptance grep also matches comments.** The card's acceptance 3 grep would also catch a comment in `sampler.py` that names the field. The builder should be told to describe it without the field name, or the grep could match an assignment only.
> - **A4. Size note wording.** The card's Size note says "the plan gives no line estimate". The plan gives R57 at 60 lines and R56 at about 75, but no total.
> - **A5. `scripts/platform_check.py` calls.** The 4.2 row for `scripts/platform_check.py` (line 1514) lists the cards that keep its calls valid. P5-W2-T2 now changes `sampler.py`, so its card should also say it keeps `Sampler.ingest`'s call valid, if it changes that signature.
>
> What I ran: `git fetch origin`; `git rev-parse`, `git log`, `git diff` (name-only, full, `--check`, stat from `c3e79d8`), `git merge-base --is-ancestor`, `git show` of PLAN.md, the card, TEMPLATE.md, models.py, sampler.py, docs/06, docs/08, docs/14, STATUS.md and P0-W3-record-review.md; `git grep` for CR and for the field in `src/submeter/collector`; and read-only grep and python scans of the piped output. I changed no file and committed, merged and pushed nothing. I did not touch the lead's checkout.
>
> Paths:
> - /code/submeter-pc-monitor/submeter-pc-monitor-extract/docs/PLAN.md (read at the branch tip)
> - /code/submeter-pc-monitor/submeter-pc-monitor-extract/docs/tasks/P0-W4-T1.md (read at the branch tip)
