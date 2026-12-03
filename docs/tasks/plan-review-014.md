# Plan review 014: the Windows setup walkthrough in the brief's index

The change: branch `plan/readme-walkthrough`, one added row in the "Reference" table of `docs/README.md`, written by the plan writer (agent a786a0a870a5f7556) on the owner's decision of 2026-12-02 (`docs/STATUS.md` section 7.16, item 8). The reply is copied word for word.

## Round 1

- Reviewer agent id: a1e73ad05f678aa3b
- Date: 2026-12-02
- Branch tip read: `5cb4af9629e21f3f7f12d221f4eefe26ba2c737b`
- Verdict: PASS
- Reply (word for word):

> PASS
>
> Plan review 014, round 1. I read origin/plan/readme-walkthrough at tip 5cb4af9629e21f3f7f12d221f4eefe26ba2c737b. It is one commit, "List the Windows setup walkthrough in the brief's index", and its merge base with origin/main is 390ea73. origin/main has since moved one commit ahead, to c7cc9d3.
>
> 1. The diff is exactly one added row and nothing else. `git diff --name-only origin/main...origin/plan/readme-walkthrough` prints only `docs/README.md`. `git diff --numstat` prints `1 0 docs/README.md`. The hunk at line 55 adds only the row at new line 58, between the claude-code-notes row and the brief.html row of the "Reference" table. No existing row is reworded, moved or removed. `git diff --check` exits 0.
>
> 2. The row is true and in the same form as its neighbours.
>    - It has two cells: a link written as `` [`reference/...`](reference/...) `` plus a description, the same as the windows-priorities and claude-code-notes rows.
>    - The link resolves. `git cat-file -t origin/main:docs/reference/windows-setup-walkthrough.md` prints `blob`, as does the same check at 5cb4af9.
>    - The description matches the file. Its title is "Setting up the two Windows PCs for Submeter". Line 3 says it was "Written 2026-12-01 for the owner". Parts 1 and 2 set up the personal PC and the work PC: tools, SSH key or anonymous clone, and the seven checks. It then starts step 1 (P0-O1, sections 1E and 1.16) and points to P0-O2 later.
>    - The STATUS pointer reads "`STATUS.md`". That matches this file's own entry at line 70 (`` | `STATUS.md` | ... ``), which is written relative to docs/. It also repeats the walkthrough's own line 3: "Where the build stands is in `docs/STATUS.md`, not here."
>
> 3. Nothing the plan or a gate counts changes.
>    - At 5cb4af9, the files matching `docs/README.md` or `docs/[01][0-9]-*.md` count 18, the same as on origin/main (gate item P0.11, plan 6.4). I counted with `git ls-tree -r --name-only` plus a grep for those two patterns, which is equivalent to the `git ls-files` command.
>    - No test or script reads docs/README.md. `git grep -n 'README.md' 5cb4af9 -- tests scripts` prints nothing and exits 1.
>    - CI passed on the tip. `gh run list --commit 5cb4af9...` shows run 47001372450 `completed success` in 1m49s. Both jobs succeeded: checks-windows and checks-linux.
>
> 4. The change is allowed, and nothing more is required.
>    - Neither role's "May change" list names docs/README.md. The lead's list is in prompt 3.1. The plan writer's list (prompt 3.2) is docs/tasks/, docs/PLAN.md, the prompt and .claude/agents/.
>    - The lead's "Never" line (prompt line 102) forbids the topic files docs/01 to docs/17, not the index.
>    - The owner's decision covers this file directly. docs/STATUS.md 7.16 item 8 on origin/main gives the question word for word, the options, and the owner's choice "Yes, list it (Recommended)". It also names this exact route: a plan writer on `plan/readme-walkthrough`, then a plan reviewer, then the lead merges. It adds "`docs/README.md` is not a file the lead edits".
>    - The change reaches main as a merge of a `plan/` branch, which is one of the commit kinds prompt section 4 allows. The same route was used for the walkthrough file itself (plan/windows-walkthrough, plan review 011, merged at `99fc09a`).
>    - The owner does not need to approve the exact wording. The only rule that asks for word-for-word approval is for AGENTS.md and CLAUDE.md (prompt 3.1). The row changes nothing in the specification: it is an index entry under "Reference". No ruling covers listing the walkthrough. `docs/review/02-rulings.md` mentions docs/README only for the counts and the "Which file wins" text, and this change touches neither.
>
> 5. The branch merges into origin/main without a conflict.
>    - From merge base 390ea73, `git diff --name-only 390ea73 origin/main` prints `docs/STATUS.md` (commit c7cc9d3).
>    - `git diff --name-only 390ea73 origin/plan/readme-walkthrough` prints `docs/README.md`.
>    - The two lists share no file.
>    - A trial merge with `git merge-tree --write-tree origin/main origin/plan/readme-walkthrough` exits 0 and gives tree 1992ee01. It writes no ref.
>
> I changed no file and committed or pushed nothing. `git status --short` in my worktree (/code/submeter-pc-monitor/submeter-pc-monitor-extract/.claude/worktrees/agent-a1e73ad05f678aa3b) prints nothing, and I never touched the lead's checkout. I ran this on Linux.

**After round 1 (2026-12-02 19:15, lead session 7).** Merged at `4a3defd`.
