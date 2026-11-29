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
