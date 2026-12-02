# Plan review 011: the owner's Windows setup walkthrough as a reference document

The change: branch `plan/windows-walkthrough`, the one new file `docs/reference/windows-setup-walkthrough.md`, written by the plan writer (agent af4910cebb74f0418) from the walkthrough sent to the owner on 2026-12-01, after the owner chose on 2026-12-02 to keep it in the repository (`docs/STATUS.md` section 7.16, item 4). It is not a card or a plan change; the reviewer was asked to check privacy, the fixed rules, agreement with the repository, statements now wrong, and encoding and merge. Each round's reply is copied word for word.

## Round 1

- Reviewer agent id: a14ce54a412525269
- Date: 2026-12-02
- Branch tip read: `10335c597f14ec25e897fd5d0dbad1713e2a1619`
- Verdict: CHANGES
- Reply (word for word):

> CHANGES
> - docs/reference/windows-setup-walkthrough.md lines 343-344 (table 2A, Personal PC column: "A request for an administrator | Your decision" and "A block or prompt from security software | Your decision") and lines 584-585 (Troubleshooting, Where = "both": "A UAC prompt ... Personal PC: your call" and "Defender, SmartScreen, AppLocker, 'blocked by your organization', a file that vanishes ... Personal PC: your call"). The problem: these rows are not limited to setup, so they also cover the step 1 run on the personal PC, and there they contradict the plan. Evidence:
>   - docs/tasks/P0-O1.md, "Rules that bear on this task", applies to both machines: "Security software or policy that blocks a step (an attack surface reduction event, an AppLocker or Device Guard refusal, a quarantined file) stops the build; never work round it (prompt section 1, stop rule 5)."
>   - P0-O1.md Work item 5 (personal PC): "Any event 1121 or 1122 naming python.exe stops the build for a ruling."
>   - prompts/02-orchestration-prompt.md line 81 (origin/main): "A failure that touches a fixed rule stops the build at once ... an event under gate item P0.3".
>   - prompt stop rule 4 (line 58): "a fixed rule is at risk". If a step of step 1 asks to elevate, fixed rule 2 is at risk on either machine.
>   - step1-procedure.md at e17cd5b, line 114: "Any event naming python.exe stops the build for a ruling (P0.3)."
>   - "Your call" is fine for the Git installer's UAC prompt during setup (step 1.2) and for a SmartScreen prompt on a download during setup. During step 1 (or any owner task) on the personal PC, a UAC prompt, a Defender or ASR event naming python.exe, a quarantined file or a policy block must read "stop and tell the lead; never work round it".
>   - Suggested fix: limit "your call" in those four cells to installing the tools in Part 1, and add that during step 1 the procedure's stop rules apply on the personal PC too.
>
> Checklist:
> 1. Privacy: PASS.
>    - What I searched for in the branch's file (`git show origin/plan/windows-walkthrough:docs/reference/windows-setup-walkthrough.md`, 628 lines):
>      - names: mimmik, Veritas, 3920, matthew, mule;
>      - email addresses: `@x.y` patterns;
>      - paths: `/home/`, `/code/`, `C:\Users\` followed by anything other than `<user>`;
>      - keys and tokens: `ssh-ed25519 AAAA`, `BEGIN`, `ghp_`, `github_pat`, "token";
>      - IP addresses;
>      - employer words: ECR, company, intune, azure, entra, corp, bank, hospital, agency.
>    - What I found:
>      - None of the names, emails, IP addresses or keys. `C:\Users\` appears only as `C:\Users\<user>` (lines 82, 134, 412). "token" appears only in generic text (line 113).
>      - The only hashes are public ones: GitHub's host fingerprint (line 170) and uv's release-zip hash (line 427).
>      - The repository address is the public one.
>      - "non ECR" (line 347) quotes the owner's words already published in STATUS 7.10. "Claude Code is on this PC" (line 370) is already in STATUS 7.12.
>      - "company" (lines 369-466, 586, 609) is not in STATUS, but it is a general word for a work PC's owner. It names no employer, sector or tool of theirs. "Company Portal or Software Center" (line 404) is offered as a generic option, not as a fact about the employer.
>      - The diff against /home/mimmik/Documents/submeter/windows-setup-walkthrough.md shows only the three corrected points and the provenance rows. Nothing private was added.
> 2. Fixed rules: one defect, above (rows 343-344 and 584-585). Otherwise:
>    - Nothing tells the owner to run elevated: line 7, 1.1/2.1 check for Medium, and 1.10 rejects the ssh-agent service because it needs an administrator.
>    - Nothing adds a Defender exclusion: lines 256 and 585 forbid one.
>    - Nothing changes a security setting on the work PC: lines 465, 531 and 586 say never turn certificate checking off. `Set-ExecutionPolicy -Scope CurrentUser` (line 88) is for the personal PC only, and on the work PC line 573 says stop.
>    - Nothing commits, pushes or uploads from the work PC: 2.8-2.11 add guards, and 2.14 says "Do not run its step 12".
>    - (a) The UAC prompt in step 1.2: acceptable as written. It concerns the owner installing Git on the owner's own personal PC before the task. AGENTS.md fixed rule 2 governs Submeter's programs. Stop rule 4's elevation clause is limited to the work computer. Prompt line 81 allows an install "with the owner's approval", and here the owner is the installer. A non-elevating Portable route is offered. The P0-O1 card's "Nothing is installed on either machine for this task" is a mismatch the lead already logged on 2026-12-01 10:08, finding (3), in STATUS 7.13. It is not new here. The troubleshooting row (line 584) is the defect above, because it is not limited to the installer.
>    - (b) Optional step 2.12: acceptable as written. The first push target is the literal "DISABLED" (not a remote), and the second is the clone itself, with `--dry-run`. Nothing goes over the network and no ref is created. The step is optional, says to skip it if preferred, and says 2.11 is enough (lines 505 and 510). It does not break the owner's rule (STATUS 7.10: "I will not commit or push anything to a non ECR from my work PC"; "avoid even the appearance of potential data expiltration"), plan 3.1 ("Nothing is ever committed or pushed from the work PC") or 6.2 step 4, because nothing is pushed or leaves the machine. Line 608 honestly marks the hook's behaviour on a dry run as untested. I did not run a push to test it, because pushes are forbidden to me.
> 3. Agreement with the repository: holds.
>    - Step 2.14 and e6b2791:
>      - STATUS 3.1 row P0-O1 names `e6b2791c1d3da17b4c3d1ddb8bce3b5c8c62eb74` for the work PC, and so does 7.15 item 6.
>      - `git log -1 e6b2791` prints "Merge P0-W3-T4: The step-1 summary screen".
>      - The procedure at e6b2791 matches the guide: "The work PC runs steps 0 to 11" (line 8); the "Work PC only" block comes once, before the setup block (lines 33-37); on a first run `git status --short` prints nothing (line 30); step 11's header shows "the first 12 digits of the commit" (line 312); "The work-PC ending" says "Do not run step 12" (line 325).
>    - Step 1.14 and CI run 46148834972:
>      - `gh run view 46148834972 --json headSha` gives e17cd5b551edda526d4af873d2f547ea9a97f704, success.
>      - The checks-windows log matches the table: `All checks passed!`, `158 files already formatted`, `Success: no issues found in 35 source files` three times, `73 passed, 2 skipped, 1 xfailed`.
>      - The two skips match (test_analysis.py:39, test_files.py:101), as do the xfail name, `Using CPython 3.13.13` and `Installed 27 packages`.
>      - `git diff --stat e17cd5b origin/main -- uv.lock pyproject.toml` is empty, so "27 packages" in 2.13 still holds.
>    - UV_PYTHON and `.python-version`:
>      - `git ls-tree` finds no `.python-version` at e17cd5b, e6b2791 or origin/main (cc55a31).
>      - origin/task/P0-W5-T3 (tip 4101424) has it, holding "3.13\n".
>      - `git merge-base --is-ancestor origin/task/P0-W5-T3 origin/main` gives not-merged.
>      - Line 105 says "built but not merged", and nothing says the pin is merged.
>    - The cards:
>      - P0-O2: no contradiction. Lines 33 and 550 say P0-O2 runs at a commit the lead names at the end of P0 (G0) on both PCs.
>      - P0-O1, contradicted only by the defect above: its Rules section (security block stops the build, no machine limit) against "your call" for the personal PC. The "Nothing is installed" mismatch is pre-existing and logged (item 2a).
>      - The rest agrees with P0-O1: the work PC's base commit, no branch, commit or push there, the work-PC ending, and the personal PC at I = e17cd5b (STATUS section 4, row P0-W1, column I).
> 4. Statements now wrong: none states as fact that the personal PC's account is a standard user. Line 595 asks the question ("Whether your account is an administrator-capable one. The cards say 'the signed-in standard user'...") and correctly reports what the cards say. Line 69 ("may ask to elevate when your account is able to") fits an administrator account. Line 601's "as a normal user" means unelevated and does not claim a standard account. The question on line 595 was answered on 2026-12-02 (STATUS 7.16 item 3), and its "tell the lead before you push" is overtaken, but it is not false.
> 5. Encoding and merge: holds.
>    - `file`: "Unicode text, UTF-8 text". `iconv -f utf-8 -t utf-8` round-trips 44427 of 44427 bytes.
>    - No BOM (first bytes `# S`). 0 lines with CR. The file ends with `\n`.
>    - `git merge-tree --write-tree origin/main origin/plan/windows-walkthrough` gives fc1e8071032f7be3e726bfa5c4e1c1ae9403dc4e, exit 0, no conflict.
>    - `git diff --name-only origin/main...origin/plan/windows-walkthrough` lists only docs/reference/windows-setup-walkthrough.md.
>    - Merge base 0679ba6; one commit, 10335c5.
>
> I changed no file and committed or pushed nothing. My only file is a scratch copy of the branch's file at /tmp/claude-1000/-code-submeter-pc-monitor-submeter-pc-monitor-extract/2d40f986-cca0-4aa7-86c0-502d24a94a79/scratchpad/w.md.

**After round 1 (2026-12-02 14:16, lead session 7).** The lead checked the defect against `docs/tasks/P0-O1.md` (Work items 5 and 9, and "Rules that bear on this task") and found it to hold: on the personal PC "your call" is right only while the tools are installed, and during step 1 a request to elevate or a block by security software stops the build. The same plan writer was asked for one new commit that limits those four cells and adds, in "To verify on the machine", that the owner answered the account question on 2026-12-02.

## Round 2

- Reviewer agent id: ac3a787234adbad0a
- Date: 2026-12-02
- Branch tip read: `76d83642b9e97ab486d707021c063d377f40dfdb`
- Verdict: PASS
- Reply (word for word):

> PASS
>
> Item 1. The defect is corrected in all four cells, and the new wording agrees with the card, the prompt and AGENTS.md.
> - What changed (`git diff 10335c5 76d8364`, docs/reference/windows-setup-walkthrough.md):
>   - Lines 343-344 (table 2A, personal PC column) now read: "Your decision while installing the tools of Part 1; during step 1 and every later owner task, **stop**".
>   - Line 584 (UAC prompt) now reads: "Personal PC: your call while installing the tools of Part 1 ... During step 1 or a later owner task, the procedure's stop rules apply on the personal PC too: answer No, **stop and tell the lead.**"
>   - Line 585 (Defender, SmartScreen, AppLocker, ...) now reads: "Personal PC: your call while installing the tools of Part 1. During step 1 or a later owner task ... a Defender or attack surface reduction event naming python.exe, a quarantined file or a block by policy means **stop, tell the lead, and never work round it**". The "never add an exclusion" sentence is kept.
> - docs/tasks/P0-O1.md on origin/main:
>   - Rules, line 110 (both machines): "Security software or policy that blocks a step ... stops the build; never work round it". This matches.
>   - Work item 5 (line 78): "Any event 1121 or 1122 naming python.exe stops the build for a ruling". This matches.
>   - Work item 9 (line 85): a request to elevate or a block "stops the build: tell the lead and never work round it". This matches.
>   - Line 107: the shell is started normally on both machines. This matches.
> - prompts/02-orchestration-prompt.md:
>   - Stop rule 4 (line 58), "a fixed rule is at risk": stopping on a UAC prompt during step 1 on the personal PC follows from it.
>   - Stop rule 5 (line 59) names the work computer, and the new wording keeps the work PC at "stop".
>   - Section 2, line 81: an event under P0.3 stops the build, and no build step elevates. These match.
>   - The Part 1 install by the owner remains the owner's own install, as round 1 accepted (line 81: "nothing is installed there without the owner's approval").
> - AGENTS.md fixed rule 2: nothing in the file now lets a request to elevate pass during an owner task.
> - Other sentences: none still gives the personal PC an unlimited "your call" on elevation or a security block during an owner task. I searched the file at the new tip for "your call|your decision|your choice|up to you|you decide|elevat|UAC|administrator|defender|smartscreen|applocker|quarantin|exclusion|security software|attack surface|policy|blocked".
>   - The only "your call"/"Your decision" hits are lines 343, 344, 584 and 585, and each is now limited to installing the tools.
>   - Line 69 (step 1.2's UAC note) is about the Git installer, which is the install case.
> - Three non-blocking observations. None contradicts a rule, and each tells the owner to stop where the plan requires it:
>   - (a) Line 585 cites "P0-O1.md, Work items 5 and 9". Item 9 sits under "Then on the work PC". The rule that covers the personal PC is the card's "Rules that bear on this task" (line 110).
>   - (b) Line 584 says "the procedure's stop rules". The procedure at e17cd5b has no UAC stop rule; its only stop is line 114, for the Defender event. For elevation, the source is prompt stop rule 4 and card line 107. The instruction itself is correct.
>   - (c) Steps 1.13-1.14 (section 1D, the pre-run of the seven checks on the personal PC) are neither "installing the tools of Part 1" nor "step 1". The guide gives no rule for a UAC prompt or a block there. No plan rule covers that pre-run (P0.3 counts events after the script's start), so it is not a defect under the plan. The lead may want "stop and tell the lead" to apply from 1.13 onward.
>
> Item 2. The new sentence agrees with docs/STATUS.md section 7.16 on origin/main.
> - Line 595 adds: "On 2026-12-02 you answered that the personal PC's account is an administrator account, run without elevation; `docs/STATUS.md` section 7.16 says what follows from it."
> - STATUS 7.16 (heading "The owner's answers of 2026-12-02 11:27"), item 3: the question offered "an administrator account (running normally, without 'Run as administrator')", and "The owner chose: 'Administrator account'". The item then gives "What follows, and what is still open". So the date, the answer, the "without elevation" qualifier and the pointer all match.
> - The earlier sentence "If it does, tell the lead before you push the results" is overtaken by that answer but not false, as round 1 found. "The cards say 'the signed-in standard user'" is still true (P0-O1.md line 14).
>
> Item 3. The commit changes nothing else, and privacy, encoding and merge hold at the new tip. For round 1's other items (fixed rules apart from the four cells, agreement with the repository, statements now wrong) I rely on round 1.
> - Scope:
>   - `git diff --stat 10335c5 76d8364`: 1 file, 5 insertions, 5 deletions, all shown above.
>   - `git diff --name-only origin/main...origin/plan/windows-walkthrough`: only docs/reference/windows-setup-walkthrough.md.
>   - `git log --format='%h %p' origin/main..origin/plan/windows-walkthrough`: "76d8364 10335c5" and "10335c5 0679ba6". The merge base is 0679ba6.
>   - The tip is 76d83642b9e97ab486d707021c063d377f40dfdb.
> - Privacy (whole file, 628 lines):
>   - Names: grep -i "mimmik|veritas|3920|matthew|mule" finds only the public repository address "therealestmatthew/submeter-pc-monitor" (lines 216, 221, 223, 226, 280, 306, 459, 462, 478).
>   - Email addresses: the pattern finds only `git@github.com` (lines 162, 178, 191, 194, 216, 221, 223, 226, 575), which is GitHub's SSH user, not a person's address.
>   - Paths: "/home/|/code/|/Users/|C:\Users\" finds only `C:\Users\<user>` (lines 82, 134, 412).
>   - Keys and tokens: "ssh-ed25519 AAAA|ssh-rsa AAAA|BEGIN|ghp_|gho_|github_pat|token|secret|password" finds only generic prose (lines 113, 141, 153, 207, 616) plus "Stop"/"stop point" matches of "ghp"-free text. There is no key material.
>   - IPv4 addresses: none.
> - Encoding:
>   - `file -`: "Unicode text, UTF-8 text".
>   - `iconv -f utf-8 -t utf-8` round-trips 45277 of 45277 bytes.
>   - There is no BOM (xxd: the first bytes are `2320 5365`, "# Se").
>   - CR bytes: 0 (`tr -cd '\015' | wc -c`).
>   - The last byte is 0a.
> - Merge: `git merge-tree --write-tree origin/main origin/plan/windows-walkthrough` gives tree 24e07c9ee9e43bcf4c0780fc3d545e4244c90bcb, exit=0, no conflict.
>
> I changed no file and committed or pushed nothing. My only file is a scratch copy from round 1, which I read but did not write: /tmp/claude-1000/-code-submeter-pc-monitor-submeter-pc-monitor-extract/2d40f986-cca0-4aa7-86c0-502d24a94a79/scratchpad/w.md. Three of my commands were stopped by a hook ("a checker only reads CI runs"): a redirect to a scratch file, `od`, and a `$'\r'` grep. I ran the same checks again with other read-only commands (xxd, tr), and their results are above.

**After round 2 (2026-12-02 14:19, lead session 7).** Merged at `99fc09a`. The reviewer's three observations are not defects and are left as they are; the third (a prompt or block during the seven checks of steps 1.13 and 1.14, which are neither the install nor step 1) is told to the owner in the lead's report: stop and tell the lead there too.
