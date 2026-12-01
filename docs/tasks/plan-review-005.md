# Plan review 005: the proposal for moving the collector to Rust

The change: branch `plan/rust-transition`, the one file `docs/proposals/rust-collector-transition.md`, written by the plan writer (agent a92e09b41db1ef673) on the owner's request of 2026-11-28 (`docs/STATUS.md` 7.13). It is a proposal: it changes nothing in version 1 and decides nothing; decision B2 stays the owner's. Each round's reply is copied word for word.

## Round 1

- Reviewer agent id: ae92a6cc721d99e3e
- Date: 2026-11-29
- Branch tip read: `d54c58c`
- Verdict: CHANGES
- Reply (word for word):

> CHANGES
>
> 1. `docs/proposals/rust-collector-transition.md:322-326`: the effort figures are wrong. The tables at :171-201 list 15 builder tasks: RS-W1 has 3 M; RS-W2 has 2 M and 2 L; RS-W3 has 4 L; RS-W4 has 2 M and 2 L. That is 7 M and 8 L. With RS-W0-T1 (S) the total is 16 tasks: 1 S, 7 M, 8 L. The document says "16 builder tasks plus the probe task … 1 S, 7 M and 9 L" and "17 builder sessions, 17 to 34 code reviews". It should say 16 sessions and 16 to 32 reviews. There are also five waves (RS-W0 to RS-W4), which :326 counts for elapsed time, but :324 counts only "4 record reviews". The total should be about 39 to 55 agent runs, not 40 to 57.
>
> 2. `:329` and `:143`: "about 26 to 30 tasks and 7 or 8 waves" for timing (a) is not worked out from any figure given. Adding RS-W1's 3 tasks to 23 gives 26. Nothing explains where the upper figure of 30 comes from.
>
> 3. `:114`, `:310` (decision 4), `:112` and `:308`, `:311`, `:312` (decisions 2, 5, 6): the places proposed for new tasks are not free.
>    - V5 and decision 4 offer "an S task in P2-W4". But P2-W4 already has 4 builders (`docs/PLAN.md:731`), and P2's only spare place is in P2-W1. `docs/PLAN.md:3304` says: "Any unplanned task in P2 needs a wave of its own."
>    - Decisions 2, 5 and 6 each add a task to P3 after P3-W3-T4. P3 has 1 spare place (`docs/PLAN.md:3294`), in P3-W6 (`:1100`).
>    - So the costs leave out at least one extra wave in P2 and one in P3. Extra waves count towards stop rule 9 (`prompts/02-orchestration-prompt.md:63`).
>
> 4. `:174-201`: several tasks depend on work in the same wave or a later one.
>    - RS-W2-T2, RS-W2-T3 and RS-W2-T4 need the types and settings that RS-W2-T1 writes, in the same wave. The scaffold only creates empty stubs.
>    - RS-W2-T3's test "the six terms of each `expected.json` tick" needs the sampler. `expected.json` is computed "by feeding the readings through `Sampler`, `Attributor` … `aggregate` and `reconcile`" (`docs/PLAN.md:758`), and the Rust sampler is RS-W3-T1, a later wave.
>    - The Rust provider trait (`:49`) is owned by no task. RS-W3-T1 uses it, and RS-W3-T2, T3 and T4 implement it, all in one wave.
>    - No path is owned by two tasks in one wave. That part passes.
>
> 5. `:186-221`: Gate RS cannot be run with the tasks listed. Nothing owns these paths, but RS.6 and gate RS need them:
>    - `.github/workflows/soak.yml` (to run the CI soak with the Rust collector);
>    - `tests/test_kill.py` (P2.5, and contract item 16's "pointing the test at the binary");
>    - `tests/tools/soak/`;
>    - a gate-RS harness that writes `RS.<k>.json` under plan 6.2's harness contract;
>    - an end-to-end replay of the recorded fixtures through the Rust pipeline (RS.3).
>
>    Also, `:206` says the soak tools are used "unchanged", while `:141` says the monitor "needs a case" for a native binary.
>
> 6. `:191-193`: no task reads Linux system counters in Rust. RS-W3-T3 is Windows only (PDH), and RS-W3-T4 reads per-process values only. But `system_raw` requires `cpu_busy_s` and `memory_available_bytes` as `NOT NULL` (`src/submeter/store/raw.py:53-55`), and reconciliation needs them.
>
> 7. `:151`, `:136` (5.1 item 2) and `:165`: these require RS-O1 on the work PC without conditions ("RS-O1 has run on both machines"; "Run the toolchain probe RS-O1 … on both machines"; "Work PC: the owner downloads the CI-built probe binary and runs it"). Decision 7 (`:313`) makes that run depend on the owner's own judgement of the employer's policy. The three places need to say the same.
>    - The "warned" outcome (`:165`) does not tell the owner never to click through a SmartScreen or Defender prompt. Clicking through would be working round security software, which stop rule 5 forbids (`prompts/02-orchestration-prompt.md:59`).
>    - Decision 7 also leaves out a cost. Run during version 1, a block on the work PC triggers stop rule 5 for the whole version 1 build.
>
> 8. `:313` (decision 7) contradicts itself, and RS-W0-T1's Owns line is incomplete (`:167`). The decision approves the toolchain "at the entry to phase RS, not now", but lets RS-W0-T1 run during version 1. That task builds a Rust crate on CI-W, which needs a Rust toolchain on CI and probably a crate (Windows bindings) now. Both are new dependencies under `AGENTS.md:49`. Producing a "CI-built probe binary" also needs a workflow change with an artefact step, which is not on RS-W0-T1's Owns line (`collector-rs-probe/` only). Being an unplanned version 1 task, it also needs a wave place.
>
> 9. Two recommendations for version 1 are not in section 8 with their costs:
>    - V9, a plan change to P2-W5-T4 (wording and one CSV column, `:118`). Decision 9 (`:315`) only refers to it.
>    - V1's optional path-list test in P2-W5-T1 (`:110`, `:96` "useful for Python too").
>
>    The Rust timing spike (`:301`, an S task plus 20 minutes of the owner's time) is also left out.
>
> 10. `:117`, `:311`, `:338` and `:93`: the dialect question covers only `redact_patterns`. Rule `cmdline` conditions in `rules.toml` are also user-written regular expressions: `re.compile(self.cmdline)` (`src/submeter/attribution/rules.py:76`) and `_pattern(self.cmdline).search(...)` (`:93`, `:45-46`). So decision 5's reason, "no pattern written under version 1 is refused afterwards", applies to them too. Contract item 8's "Missing" column and section 9 item 4 should name them.
>
> 11. `:331-343`: section 9 leaves out these differences found elsewhere in the document:
>    - **Rust on Windows and Python on Linux.** 5.1 item 3 and decision 10 propose this. It conflicts with "Linux must work from the same code" (`AGENTS.md:3`), "Linux runs polled from the same codebase" (`docs/01-overview.md:25`) and `docs/17-build-prompt.md:21`.
>    - **V5 reverses the brief.** It makes `docs/06` the raw DDL specification, where `docs/06-storage.md:45` says the columns "start from" `raw.py`.
>    - **Decision 8 adds a setting.** `collector.implementation` is a new setting in `docs/08`.
>    - **V7 adds new interface text.** It sets collector exit codes, which no brief file gives.
>
> 12. `:40`: "P1 builds it before any decision on Rust (`docs/PLAN.md:2764`)" is wrong. `:2764` says "The decision point is the P0 gate … P1 does not depend on it". So B2 is decided before P1 starts.
>
> 13. `:41`: "P2.1 (6) and P2.6 measure holders in the soak (`:2243`)". P2.6 (`docs/PLAN.md:2243`) has no item about holders. Only P2.1 (6) requires a holder pid (`--expect-holder`).
>
> 14. `:74`: "the pid files of the server and of holders". Holders have no pid files. `docs/PLAN.md:781` says "`self_pids` from the pid files and the holder pids in live run files", and holders' pids are recorded in run files (`docs/06-storage.md:16`).
>
> 15. `:102` and `:220`: "no elevated token in every soak (P2.1 (5), P2.6 (7))". P2.1 (5) covers sockets only. P2.1 (7) says "Token elevation is recorded but not judged on CI-W, whose runner is an administrator" (`docs/PLAN.md:2238`). So RS.8's "no elevated token at every soak sample (in RS.6)" cannot be judged on the CI soak.
>
> 16. `:19` and `:340`: the citations for R151 are imprecise. R151's decision at `docs/review/02-rulings.md:132` is "Windows only, with Linux polled and covered by CI". It does not mention psutil. "Component 05 is not in v1, and Linux runs the psutil provider" is I12's assumption at `:156`, not `:155`. `docs/PLAN.md:248` is correct.
>
> 17. Statements not established from the repository and not marked "to verify":
>    - **"Rust has no psutil"** (`:50`, `:137`, `:293`). Whether a portable Rust crate for process reading would do (`sysinfo` is a candidate) is not considered. It decides whether a Rust Linux reader has to be component 05, and so whether timing (a) conflicts with R151 at all.
>    - **"Rust's `Iterator::sum` adds in order"** and the order of `HashMap` iteration (`:288`).
>    - **"Publisher rules and path rules treat the two differently"** (`:245`).
>    - Also, `:156` says the stub scaffold is "the same device as plan choice C8". C8 is registration by discovery (`docs/PLAN.md:2008`), not stubs written in advance.
>
> 18. Missing for the owner's decision:
>    - **V4 and decision 3 (golden raw rows).** Each later change to the raw writer after P2-O1 makes the rows stale: P3-W1-T4 owns `store/raw.py` (`docs/PLAN.md:920`), and P5 fills the GPU columns. The rows sit in `tests/fixtures/recorded/`, which belongs to the owner task P2-O1 (`:865`). So every such task must regenerate them in a folder the owner owns. That upkeep cost is not stated.
>    - **Decision 6 (validated JSON).** It does not say how the JSON reaches the Rust collector: a pipe, or a file. If a file, which program writes it, under the one-writer rule.
>
> **Checklist**
>
> - **Only the one file changed:** yes. `git diff --name-only origin/main...origin/plan/rust-transition` prints only `docs/proposals/rust-collector-transition.md`. One commit, `d54c58c`, on base `90f699f`. `origin/main` (`5a1e9ad`) adds one line to `docs/STATUS.md` after line 396, so the STATUS lines the document cites (:15, :371) do not move.
> - **States it is a proposal:** yes, in its first paragraph (`:3`, "It decides nothing").
> - **Nothing presented as decided:** the document presents no ruling, gate number, decision of plan 5.6 (B2 included), choice of 5.7, dependency, or wording of AGENTS.md or the brief as changed or decided. RS.3 and RS.7 are marked "(proposed)".
> - **Every version 1 recommendation in section 8 with its cost:** fails, defects 3, 8 and 9.
> - **Citation sample (2):** over 60 checked at `90f699f`.
>   - Correct: `docs/11-language.md` :7, :9, :11, :13-19, :16, :17, :23-25. `docs/PLAN.md` :226-229, :248, :397, :409-410, :456, :461-469, :504, :610, :619, :629, :653, :682, :695, :705, :716, :758, :780-781, :811-812, :854, :1975, :2001, :2179, :2182, :2554, :2598, :2711-2712, :2742, :2747, :2762-2779, :2788, :2805, :2809, :3304, :3311, :3322, :3339, :3436. `docs/06-storage.md` :9-19, :39-41, :45, :53, :56-57, :123-125, :129. `docs/08-configuration.md` :56-70, :102, :116, :207. `docs/05-data-flow.md` :5, :27-29, :43-49. `docs/13-build-list.md` :14, :37. `docs/14-baseline-modules.md` :177, :216-233, :235-248, :250-273, :275-295, :297-320, :345-369, :361. `docs/17-build-prompt.md` :63, :299. `AGENTS.md` :9-11, :25-33, :39-49. `src/submeter/privacy/redact.py` :27-29. `src/submeter/attribution/rules.py` :83-97, :245. `src/submeter/collector/sampler.py` :59. `src/submeter/store/raw.py` :1-8, :33-57, :60-62, :84-88. `src/submeter/store/files.py` :3-6, :196-220, :244-297, :255-256. `tests/test_layers.py` :64-71. `pyproject.toml` :32. `.github/workflows/ci.yml` header and runner labels. `docs/STATUS.md` :15, :371, 7.10, 7.12, PD-001/PD-004, section 11 times. Test counts 5/5/9 and all ten named tests exist.
>   - Wrong or unsupported: :40, :41, :74, :102/:220, :19/:340 (defects 12 to 16).
>   - C1 (`docs/PLAN.md:2001`) and R151 are covered in those lists.
> - **Fixed rules (3):** no breach in the proposal itself. RS-W4-T2 reads Job Objects only; RS-W1-T3 checks for `requireAdministrator` and network crates.
> - **Work-PC standing rules (3):** fails, defects 7 and 8 (unconditional work-PC runs, no rule against clicking through a warning, stop rule 5 cost unstated).
> - **Single-writer rule (3):** RS-O3 keeps it with a separate `SUBMETER_HOME` per collector. Decision 6 leaves a gap (defect 18).
> - **Layer rule (3):** the crate sits outside `src/` and outside the walk in `tests/test_layers.py`. No breach.
> - **"To verify" marking (4):** most tool, toolchain and crate claims are marked. Defect 17 lists the unmarked ones.
> - **Paths per wave (5):** no path repeats inside RS-W1, RS-W2, RS-W3 or RS-W4 (all Owns lines listed and compared). Dependency order fails (defect 4), and some needed paths have no owner (defects 5 and 6).
> - **Effort estimate (5):** fails, defects 1 and 2.
> - **Section 9 completeness (5):** the R151 conflict is listed (item 6). Other differences are missing (defect 11).
> - **Missing points (6):** defects 3, 7, 10, 17 (the `sysinfo` question) and 18.
> - **Nothing changed:** I only ran read-only git commands in `/code/submeter-pc-monitor/submeter-pc-monitor-extract/.claude/worktrees/agent-ae92a6cc721d99e3e`. Nothing was edited, committed or pushed, and the lead's checkout was not touched.

## Round 2

- Reviewer agent id: a38df80827bac20a9
- Date: 2026-11-30
- Branch tip read: `7db257a78d8b7cd042be7c3d1b3052d7ca79b5f5`
- Verdict: CHANGES
- Reply (word for word):

> CHANGES
>
> 1. **`:6`, `:20-23`, `:351`: the summary is wrong, and the two timings leave out a case.** Line 6 says Rust "comes sooner only if probe 2 shows at gate P0 that the Python collector is too expensive". Plan 8.2 says otherwise at `docs/PLAN.md:2764`: "There is a second decision point at the P2 gate: if the version 1 collector breaks the budget in the owner's 24-hour soak (P2.6) where the prototype did not, B2 goes back to the owner with both figures." Neither timing (a) nor timing (b) covers B2 coming back after P2 is built. Decision 6 (`:351`) relies on "the P2 decision point", but the body no longer explains or cites it. Round 1's V9 cited `:2764`; that citation is gone.
>
> 2. **`:146-154`, `:388`: the timing (a) count does not follow from its own list or from plan 8.2.**
>    - (a) "One fewer if C1 is overturned" takes away a task that is not in the six listed at `:147-152`. Plan 8.2 also says the providers "(P2-W2-T1, P2-W2-T2, P2-W2-T3, P2-W3-T4) are rewritten for the collector and kept in Python as well only if C1 stands" (`docs/PLAN.md:2779`). With C1 kept, which decision 15 recommends, up to four Python provider tasks stay beside their Rust rewrites. So 29 is too low by up to four, and overturning C1 removes up to four tasks, not one.
>    - (b) `:388` says "from 6 to at least 8 waves" for a range of 27 to 30 tasks. At 4 builders a wave, 27 tasks need at least 7 waves (27 ÷ 4 = 6.75).
>
> 3. **`:140` against `:147`, `:172`: the order is impossible.** Point 2 runs RS-O1 "before the replanned P2 is approved". RS-O1 runs "after RS-W0", from RS-W0-T1's procedure and probe (`:170`, `:174`). But point 8 counts RS-W0-T1 as a task inside the replanned P2. RS-W0-T1 needs a place before that plan is approved, either a P1 wave place or a wave of its own. That place and its cost are not stated.
>
> 4. **`:8` against `:380-384`: the effort ranges do not match.** The body works out "46 at the least … 65 at the most" from 19 builder sessions (`:383`). The summary puts that next to "19 to 32 builder sessions". At 32 sessions there are 13 more builder runs, plus their reviews, so 65 is not the upper end. The table itself is right; my recount is in checklist item 1.
>
> 5. **Dependencies and ownership inside the Rust waves.**
>    - (a) `:214-217`: RS-W4-T2 (Job Objects), RS-W4-T3 (Windows GPU) and RS-W4-T4 (Linux GPU) are written in the same wave as RS-W4-T1, the program that must call them. No RS-W5 task owns `collector-rs/src/program.rs` or `main.rs` (`:223-225`), so no task connects these readers to the collector. In the Python plan, later tasks own `loop.py` for exactly this: P3-W2-T4 (`docs/PLAN.md:963`) and P5-W2-T2 (`:1365`). As written, RS-W5-T2's replay of P5-O1's GPU fixtures (`:224`), RS.3 (`:246`) and RS.6's live group reads cannot pass. Also, RS-W1-T3 writes "the provider trait" in the singular (`:190`), while P2-W1-T1 has process, system, group and extended protocols (`docs/PLAN.md:619`).
>    - (b) `:198`, `:205`: `tests/test_rust_raw.py` (RS-W2-T3) reads "a Rust-written file", and `tests/test_rust_keys.py` (RS-W3-T1) compares "Rust's key" with Python's. Both need Rust code that Python can run. Until RS-W4-T1 writes `main.rs`, the only binary is RS-W0-T1's probe (`:170`). Neither task owns an entry point, such as a binary or an example, that writes the file or prints the key.
>
> 6. **`:248`, `:250`: no task owns the tools that gate items RS.5 and RS.7 need.**
>    - RS.5 repeats P0.9: CPU per tick with user and kernel time apart, the 300-process figure from two points, and private bytes every 10 s. Probe 2 cannot do this for Rust, because it drives Python's `Sampler` inside its own process (`docs/PLAN.md:461-469`).
>    - RS.7 compares the two collectors per workload over 10-minute windows. RS-W1-T1's tool only checks whether rows are equal (`:188`).
>    - Neither tool is on any Owns line from RS-W0 to RS-W5.
>
> 7. **Round 1's defect 7 is only partly answered: in some places the work PC is still not optional.**
>    - Optional at `:140`, `:162`, `:290` and `:359`.
>    - Still required at:
>      - `:172` ("on both machines");
>      - `:174` ("On each machine");
>      - `:232` (RS-O2: "The work PC builds at the same commit and gives the trigger word");
>      - `:248` (RS.5's pass criterion: "The work PC gives its word").
>    - `:290` says that without the work-PC run "gate RS has the personal PC only … (RS.5's word missing)". But a gate item whose pass criterion includes that word cannot pass without it.
>
> 8. **`:290`, `:359`: the writer's own wording is not marked as the writer's.** "Only if the owner judges it acceptable under the employer's policy; otherwise ask the employer's IT first" sits in 6.2 straight after "What follows from it:" under the owner's statement. It is written as a fact ("It happens only if…"), not as a choice in decision 9, and nothing says it is the writer's wording rather than the owner's.
>    - My judgement: keep the substance. Whether the work PC runs RS-O1 and RS-O2 should be the owner's choice, as in `docs/STATUS.md` 7.12, where the owner chose which sessions run there.
>    - But mark it as the proposal's suggestion and make it an option of decision 9. Drop "otherwise ask the employer's IT first", or offer it as an option. It tells the owner how to deal with the employer, which the owner has not asked for. The owner has said "I know how to configure my environment" (7.10) and that compiling there "should be fine" (7.13).
>
> 9. **`:390-406`: section 9 is incomplete for the document as it now stands.**
>    - V10 (`:131`) and decision 8 (`:353`) have the collector start CLI child processes and read their output through a pipe. The brief says "Three programs share nothing but files on disk" (`docs/17-build-prompt.md:53`; `docs/05-data-flow.md:5`) and "Files are the only channel to the running programs" (`docs/17-build-prompt.md:61`).
>    - V10 adds a new command, `submeter rules show --json`. The brief names only `rules test` (`docs/13-build-list.md:70`; `docs/17-build-prompt.md:253`).
>    - RS-O1 (a toolchain install and a build) and RS-O2 (probe runs) add work-PC sessions beyond plan 3.1's list (`docs/PLAN.md:230`: "the owner runs P0-O1 and P0-O2 there and, from P1 on, only the owner check run…"). They also go beyond the owner's answer "Short checks only" (`docs/STATUS.md` 7.12).
>
> 10. **`:354-359`: decision 9's option of running RS-W0-T1 during version 1 leaves out a cost.** RS-W0-T1 adds a Rust job to `ci.yml` and a Rust crate (`:170`). That makes `AGENTS.md`'s checks list (`:25-33`) and "three at runtime" (`:49`) out of date during version 1. So decision 14, which `:364` recommends "then, not now", would come forward, with its approval and a new lead session (`docs/PLAN.md:3322`).
>
> 11. **Claims not established from the repository and not marked "to verify" (outside section 6, whose blanket note at `:255` covers only that section):**
>     - `:337`: "The Python collector's 35 MB of unique memory … is mostly interpreter and libraries." `docs/11-language.md:15` says only "Higher memory".
>     - `:405`: PyO3 with maturin "would keep the interpreter's memory and make every `uv sync` need Rust". The same maturin point is marked "(to verify)" at `:313`.
>
> 12. **`:275`, `:279`, `:292`: three `docs/STATUS.md` line citations are wrong against `origin/main` (`5617601`).** `:401`, `:351` and `:373` are now `:407`, `:357` and `:379`. They are right at the base the document declares (`e53f7a6`, `:16`), but `:16` vouches only for the plan, the brief and the source. Once merged, they point at the wrong lines. Citing by section and date would fix it: 7.13 at 2026-11-28 16:34, 7.10, 7.12.
>
> **Checklist**
>
> 1. **Round 1's 18 defects:** 13 are answered, 4 in part, 1 not.
>    - Answered: 3, 6, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17 and 18.
>      - 12 to 16: `:53`, `:54`, `:86`, `:114`, `:251`, `:32` checked against the plan and the rulings.
>      - 17: `sysinfo` (`:63`, `:305`) and `Iterator::sum` (`:324`) are now marked; the publisher claim is removed; C8 is corrected (`:164`).
>      - 18: decision 3 gives the upkeep; decision 8 gives a pipe, not a file.
>    - In part:
>      - Defect 2: worked out now, but see my defect 2.
>      - Defect 4: the round 1 cases are fixed (RS-W2 depends on RS-W1-T3; the `expected.json` check moved to RS-W5-T2; RS-W1-T3 owns the trait), but there are new same-wave problems (my defect 5).
>      - Defect 5: `soak.yml`, `tests/test_kill.py`, `tests/tools/soak/`, the gate-RS harness and the replay now have owners (`:224-225`), but RS.5 and RS.7 do not (my defect 6).
>      - Defect 7: my defect 7.
>    - Not answered: defect 1's correction is right, but its numbers clash with the summary (my defect 4).
>    - My effort recount from the tables at `:166-225`:
>
>      | Wave | Tasks | Sizes |
>      | --- | ---: | --- |
>      | RS-W0 | 1 | 1 L |
>      | RS-W1 | 3 | 2 M, 1 L |
>      | RS-W2 | 4 | 1 M, 3 L |
>      | RS-W3 | 4 | 1 M, 3 L |
>      | RS-W4 | 4 | 1 M, 3 L |
>      | RS-W5 | 3 | 3 M |
>      | **Total** | **19** | **8 M, 11 L** |
>
>      This matches `:378`. 19 + 19 + 6 + 1 + 1 = 46 and 19 + 38 + 6 + 1 + 1 = 65 match `:383`, and 19 × 1.7 ≈ 32 matches `:384`.
>    - Ownership: I listed every Owns line in each wave. No path repeats inside RS-W1, RS-W2, RS-W3, RS-W4 or RS-W5.
>    - Version 1 places against the plan:
>      - V3 in P3-W6: no overlap with `:1105`, `:1115` or `:1125`.
>      - V8 and V10 in P4-W4: no overlap with `:1273` or `:1283`, or with each other.
>      - V5 after P2-W6, which owns `docs/06` (`:832`).
>      - The spare-place counts at `:1100`, `:1268` and `:1426` are right.
>
> 2. **The owner's statement:**
>    - Quoted word for word, double space included. I compared the bytes of `:275` with `docs/STATUS.md:407` on main using `cmp`, and they are identical. It is marked "the owner's statement, not a measurement" (`:275`).
>    - Compiled on the work PC, with nothing copied there: `:7`, `:269`, `:271` and `:277`. A grep for copy, download and artefact found no other path onto the work PC.
>    - Toolchain without administrator rights as a requirement and RS-O1's first subject: `:259`, `:278` and `:175`.
>    - Nothing committed or pushed from the work PC: `:180` and `:279`.
>    - Stop rules 4 and 5 cover the install, the crate fetch, the build and the first run, with no prompt clicked through: `:181` and `:280`, against `prompts/02-orchestration-prompt.md:58-59`.
>    - Fails on the writer's wording (my defect 8) and on the places where the work PC is still required (my defect 7).
>
> 3. **Nothing presented as decided:** holds. No ruling, gate number, B2, choice of 5.7, dependency or `AGENTS.md` wording is changed (`:14-15`, `:27-34`), and RS.3 and RS.7 are marked "proposed" (`:240`).
>    - Every version 1 recommendation is in section 8 with a cost: V1 → 5, V3 → 2, V4 → 3, V5 to V7 → 4, V8 → 7, V9 → 6, V10 → 8, and the timing spike → 16. One cost is missing (my defect 10).
>    - Section 9 is incomplete (my defect 9).
>
> 4. **Fixed rules, single-writer and layer rules:** no breach in anything proposed.
>    - RS-W4-T2 only reads Job Objects.
>    - RS-W0-T1's check covers `TerminateProcess`, `SetPriorityClass`, `std::net`, network crates and `requireAdministrator`.
>    - RS-O3 keeps one writer per file through separate `SUBMETER_HOME` folders; V10's pipe writes no file.
>    - The crate is outside `src/` and outside `tests/test_layers.py`.
>    - Crate fetching (`:282-285`) is described accurately: these are developer tools downloading code, the same as the `uv sync` in the owner check run (`docs/PLAN.md:2052`). Which hosts, the employer's network and an offline toolchain are marked as open.
>
> 5. **Unmarked claims:** `:337` and `:405` (my defect 11). Everything else outside the repository is marked, or covered by section 6's note at `:255`.
>
> 6. **Citations:** I checked over 80 against `origin/main`. The plan, the brief, `src`, `tests`, `prompts`, `AGENTS.md` and `docs/review` are unchanged from `90f699f` (`git diff --quiet` with no output).
>    - Correct:
>      - `docs/review/02-rulings.md` :132, :156.
>      - `docs/17-build-prompt.md` :21, :53, :61, :63, :253, :299.
>      - `docs/01-overview.md:25`.
>      - `AGENTS.md` :3, :25-33, :39, :49, :52-54.
>      - `docs/13-build-list.md` :14, :37, :70.
>      - `docs/06-storage.md` :9-19, :13, :16, :18, :19, :39-40, :41, :45, :53, :57, :123-125, :129.
>      - `docs/08-configuration.md` :56-70, :102, :116, :207.
>      - `raw.py` :1-8, :53-55, :60-62, :84-88.
>      - `files.py` :3-6, :196-220, :244-297, :255-256.
>      - `rules.py` :45-46, :76, :83-97, :93, :245.
>      - `redact.py:27-29`; `sampler.py:59`.
>      - `prompts/02-orchestration-prompt.md` :58-59, :63.
>      - `docs/14-baseline-modules.md` :305-313, :353-356, :361.
>      - `docs/05-data-flow.md` :5, :43, :44, :46-47.
>      - `docs/reference/windows-priorities.md:33-44`.
>      - `docs/PLAN.md` :228, :397, :409-410, :456, :461-469, :504, :619, :629, :653, :682, :695, :705, :716, :781, :811, :812, :865, :920, :1100, :1105, :1115, :1125, :1268, :1426, :1975, :2001, :2008, :2238 (P2.1 (2), (5), (6), (7)), :2243 (P2.6 (5) to (7)), :2244, :2598, :2699, :2711, :2712, :2742, :2764, :2769-2770, :2776, :2777, :2779, :2788, :3304, :3322.
>      - Plan 1.2 has rows D1 to D18.
>      - `docs/STATUS.md` section 11's P0-W2 times, 09:21 to 15:26.
>    - Wrong: `docs/STATUS.md` :401, :351 and :373 (my defect 12).
>
> 7. **No new contradictions:** fails.
>    - Agree everywhere: 19 tasks, 6 waves, 16 decisions; "six" version 1 changes are decisions 2, 4, 5, 6, 7 and 8; every decision and section-9 number I followed points to the right place.
>    - Contradictions: the summary against the body (my defects 1 and 4), the order in timing (a) (my defect 3), and timing (a)'s wave floor (my defect 2b).
>
> 8. **Only the one file changed:** holds. `git diff --name-only origin/main...origin/plan/rust-transition` prints only `docs/proposals/rust-collector-transition.md`. The commits are `d54c58c` and `7db257a`, on base `90f699f`.
>
> **Advice only (not defects):**
> - If decisions 7 and 8 are both taken, V8 and V10 fill both spare places in P4-W4. Decision 9's version 1 option would then have only P5-W4 left.
> - Say how RS-W5-T3's soak starts the Rust collector: by its path, or through RS-W5-T1's setting, which is written in the same wave.
> - V10's collector has to find the `submeter` command. That is the same lookup that `:314` rejects for finding the binary.
> - Mark as "to verify" whether rustup or cargo sends anything besides the downloads, such as a self-update check.
> - The owner's view quoted at `:25` is not recorded in `docs/STATUS.md` 7.13. That is for the lead to do.
>
> **What I ran:** `git fetch origin`, `git rev-parse`, `git log`, `git diff --name-only`, `git diff --stat` and `--quiet`, `git show`, `git grep` and `git archive` into the session scratchpad, then `grep`, `awk`, `sed` and `cmp` on those copies. I changed no file in the repository, committed nothing, pushed nothing, and did not touch the lead's checkout. The only files I wrote are read-only copies in `/tmp/claude-1000/-code-submeter-pc-monitor-submeter-pc-monitor-extract/e30c85d1-93b4-43e1-8c9b-a29f17355ddf/scratchpad/`.
