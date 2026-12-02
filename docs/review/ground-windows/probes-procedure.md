# P0-O2 on the Windows machines: the three probes and a second platform check

This is the owner's procedure for P0-O2 (`docs/tasks/P0-O2.md`; `docs/PLAN.md` 3.4, P0-O2), run at the P0 gate commit G0. It runs the owner check run of `docs/PLAN.md` 6.2 step 4, the three probes, the platform check a second time, the start-up timing and the Defender query a second time, and saves each output in its own file under `docs/review/ground-windows/probes/`. The files decide B1 (`job-object-*.txt`), B2 (`bulk-snapshot.txt`) and B3 (`autostart.txt`), and are read by the gate reviewer for P0.2 (b), P0.3, P0.8, P0.9, P0.10 and P0.14 (`docs/PLAN.md` 6.4).

It runs on two machines, at the same commit G0 (`docs/PLAN.md` 3.1, Owner tasks; 6.2 step 4; `docs/STATUS.md` 7.10 and 7.12):

- **The personal Windows 11 PC** runs steps 0 to 9. Step 8's summary screen is a check of the run; the files are the evidence, pushed in step 9.
- **The work PC** runs steps 0 to 8, without step 6, and ends at the work-PC ending after step 8. Step 8 shows one word per item on the screen; the owner tells the lead each word. The work PC makes no branch, commit or push, and nothing is copied off it.

It takes about 2 hours on each machine, attended, of which probe 2 alone takes about 80 minutes. Nothing here needs administrator rights, changes a process or a setting, or sends anything anywhere except the final push to `origin` on the personal PC only. The probes start and end only processes of their own; probe 3 registers one scheduled task of its own and deletes it again.

Rules for every step:

- Use a PowerShell window started normally: from the Start menu, not "Run as administrator". Windows PowerShell 5.1 and PowerShell 7 both work. The personal PC's account is an administrator account (`docs/STATUS.md` 7.16 item 3): a window started normally still runs without elevation, and that is how every step here is run.
- Paste the blocks in order into the same window, from the repository root. A step uses variables an earlier step set; after a new window is opened, paste step 0's setup block first.
- Every file is written through `Out-File -Encoding utf8`. Windows PowerShell 5.1 writes UTF-16 with a bare `>`, which `git grep` and the review tools cannot search (`docs/PLAN.md` 6.2 step 4). Never use `>` in PowerShell here.
- Every file starts with a line `$ <command>` and ends with a line `exit=<code>`, as `docs/PLAN.md` 6.2 (evidence layout) asks. The function `Run` of step 0 writes both; the one line typed at Claude Code's prompt in step 2 writes both itself.
- If a step fails, keep its file as it is and go on. A failing check is a finding (it becomes a fix task, `docs/PLAN.md` 5.5), not something to fix during this run. The exceptions are the stops named in steps 2, 3 and 7 and the one below.
- A request to elevate, or a block by security software or policy (an attack surface reduction event, an AppLocker or Device Guard refusal, a quarantined file), on either machine, stops the run and the build: tell the lead, and never work round it (`docs/tasks/P0-O1.md` Work 9; `prompts/02-orchestration-prompt.md` section 1, stop rules 4 and 5).

## 0. Set up

Open PowerShell normally, go to your clone of the repository, and check out G0, the commit the lead names for P0-O2 on both machines.

**A restart on the work PC.** When you start a new run on the work PC after an earlier attempt there, and that attempt's output is discarded (not when you continue a run after the window closed), first run the restore lines of the work-PC ending, after step 8. Run them from the repository root (after `cd <your clone>`), and before `git switch --detach`. They clear the earlier attempt's files under `probes/`, so that a step skipped or broken off this time shows `unavailable` on step 8's screen, never the earlier attempt's word.

```powershell
cd <your clone>
git fetch origin
git switch --detach <G0, the commit the lead names>
git status --short              # must print nothing on a first run
```

Then paste this setup block. It sets the console and Python to UTF-8, makes the evidence folder and its `checks` folder, and defines the function `Run`, which prints `$ <command>`, the command's output and `exit=<code>`, so that each step pipes it into its own file. Paste it again in every new PowerShell window the run uses (the VS Code terminal of step 2), and again after a window was closed.

```powershell
$ErrorActionPreference = "Continue"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8   # read uv's and Python's output as UTF-8
$env:PYTHONIOENCODING = "utf-8"                             # and have Python write it as UTF-8
$d = "docs\review\ground-windows\probes"
New-Item -ItemType Directory -Force $d | Out-Null
New-Item -ItemType Directory -Force "$d\checks" | Out-Null

function Run([scriptblock]$Command) {
  $text = $Command.ToString().Trim()
  Write-Host "running: $text"
  "`$ $text"
  $global:LASTEXITCODE = 0
  $failed = $false
  try {
    & $Command 2>&1 | ForEach-Object {
      if ($_ -is [System.Management.Automation.ErrorRecord]) { "$_" } else { $_ }
    } | Out-String -Stream -Width 4096
  } catch {
    "$_"
    $failed = $true
  }
  $code = if ($LASTEXITCODE) { $LASTEXITCODE } elseif ($failed) { 1 } else { 0 }
  Write-Host "exit=$code"
  "exit=$code"
}
```

## 1. The check run

The owner check run of `docs/PLAN.md` 6.2 step 4, with the same names and the same commands, saved in `probes\checks\` through `Run`. Step `7-pytest` takes a few minutes.

```powershell
Run { git rev-parse HEAD; git status --short } | Out-File -Encoding utf8 "$d\checks\0-commit.txt"
Run { whoami /groups | Select-String "Mandatory Level" } | Out-File -Encoding utf8 "$d\checks\0-integrity.txt"
Run { uv sync --locked } | Out-File -Encoding utf8 "$d\checks\1-sync.txt"
Run { uv run ruff check } | Out-File -Encoding utf8 "$d\checks\2-ruff-check.txt"
Run { uv run ruff format --check } | Out-File -Encoding utf8 "$d\checks\3-ruff-format.txt"
Run { uv run mypy src tests } | Out-File -Encoding utf8 "$d\checks\4-mypy.txt"
Run { uv run mypy --platform win32 src tests } | Out-File -Encoding utf8 "$d\checks\5-mypy-win32.txt"
Run { uv run mypy --platform linux src tests } | Out-File -Encoding utf8 "$d\checks\6-mypy-linux.txt"
Run { uv run pytest -m "not owner_machine and not session and not hardware and not soak" -rsxX } | Out-File -Encoding utf8 "$d\checks\7-pytest.txt"
Run { uv run pytest -m "owner_machine or session or hardware" -rsxX } | Out-File -Encoding utf8 "$d\checks\8-marked.txt"
```

`0-commit.txt` holds G0 and one status line, `?? docs/review/ground-windows/probes/`, the folder this run is writing. `0-integrity.txt` must read `Medium Mandatory Level`. `High Mandatory Level` means the window is elevated and the run does not count: close it, open PowerShell normally and start again. Each of `1-sync.txt` to `7-pytest.txt` should end `exit=0`. `8-marked.txt` should end `exit=0`, or `exit=5` when every test is deselected (pytest's summary line then reports only deselected tests), which also passes.

## 2. Probe 1 in three shells

Probe 1 (`scripts/probes/job_object.py`, P0.8, B1) runs once from each of three shells, each saved to its own file. First the time the probes start, in its own file, because step 7 looks for Defender events after it:

```powershell
Run { (Get-Date).ToString("o") } | Out-File -Encoding utf8 "$d\probes-start.txt"
```

**In Windows Terminal**, in this same PowerShell window:

```powershell
Run { uv run python scripts/probes/job_object.py terminal } | Out-File -Encoding utf8 "$d\job-object-terminal.txt"
```

**In the VS Code terminal.** Start VS Code normally, from the Start menu or from a PowerShell window started normally, never with "Run as administrator"; open the clone's folder in it; open a terminal (PowerShell) there; paste step 0's setup block into it; then:

```powershell
Run { uv run python scripts/probes/job_object.py vscode } | Out-File -Encoding utf8 "$d\job-object-vscode.txt"
```

**In Claude Code's shell.** Start Claude Code normally in the clone's root, from a PowerShell window started normally (`cd <your clone>`, then `claude`), never from a window opened with "Run as administrator". Type the line at Claude Code's `!` prompt by your own hand: no agent runs it, and nothing in Claude Code is asked to do anything. Where Git for Windows is installed, Claude Code runs `!` lines through Git Bash, and this is the line (bash writes UTF-8):

```bash
{ echo '$ uv run python scripts/probes/job_object.py claude-code'; uv run python scripts/probes/job_object.py claude-code; echo "exit=$?"; } > docs/review/ground-windows/probes/job-object-claude-code.txt 2>&1
```

Where Git for Windows is not installed, Claude Code runs `!` lines through its PowerShell tool (`docs/reference/claude-code-notes.md:8`), and this is the line. It sets what it needs itself, so it does not need step 0's setup block:

```powershell
$d = "docs\review\ground-windows\probes"; $env:PYTHONIOENCODING = "utf-8"; try { [Console]::OutputEncoding = [System.Text.Encoding]::UTF8 } catch {}; & { '$ uv run python scripts/probes/job_object.py claude-code'; uv run python scripts/probes/job_object.py claude-code 2>&1 | ForEach-Object { "$_" }; "exit=$LASTEXITCODE" } | Out-File -Encoding utf8 "$d\job-object-claude-code.txt"
```

Why each program must be started normally: a terminal has the rights of the program it runs in. Probe 1 and the summary screen do not show elevation, and only this PowerShell window has `checks/0-integrity.txt` to show it. On an administrator account (the personal PC's is one, `docs/STATUS.md` 7.16 item 3), a VS Code or a Claude Code started with "Run as administrator" would give probe 1 a `pass` from a run that is no evidence for a standard user. If either was not started normally, close it, start it again normally and run its line again.

Nothing is installed for probe 1's step f: where node or bash is absent, the probe skips step f and says so (B16, `docs/STATUS.md` section 6).

Each file ends with the decision line `B1: ...`. A `B1: stop and ask` line in any shell, on either machine, means step a or b failed, and that stops the build: tell the lead now (`docs/PLAN.md` 6.4, P0.8; `prompts/02-orchestration-prompt.md` section 1, stop rule 3).

## 3. Probe 2: the bulk snapshot

Back in the PowerShell window of step 1. This takes about 80 minutes. Leave the machine at its usual load and start no other heavy work while it runs (P0-O2 Work 3). The probe starts 150 idle processes of its own and ends them itself.

```powershell
Run { uv run python scripts/probes/bulk_snapshot.py } | Out-File -Encoding utf8 "$d\bulk-snapshot.txt"
```

`bulk-snapshot.txt` must hold the line `running as: a standard user`. A window started normally gives it, even on an administrator account (`docs/STATUS.md` 7.16 item 3); any other `running as:` line means the run is not evidence: start it again in a window started normally. Its last line is the trigger line. A `trigger: fires` line, on either machine, stops the build: tell the lead now (`docs/PLAN.md` 6.4, P0.9; `prompts/02-orchestration-prompt.md` section 1, stop rule 2).

## 4. Probe 3: autostart

```powershell
Run { uv run python scripts/probes/autostart.py } | Out-File -Encoding utf8 "$d\autostart.txt"
```

The probe registers a logon task of its own as you, reads it back, starts it once and deletes it. A refused registration is a result, never retried with more rights (`scripts/probes/autostart.py`, its docstring): the file then ends `B3: HKCU Run key`. If the file holds a line starting `problem: the delete FAILED`, remove the task `\SubmeterAutostartProbe` yourself in Task Scheduler (Task Scheduler Library), as the probe says.

## 5. The platform check again

```powershell
Run { uv run python scripts/platform_check.py } | Out-File -Encoding utf8 "$d\platform-check.txt"
```

`platform-check.txt` must print `administrator or root: False`. A line starting `FAIL` is a finding (`docs/reference/windows-priorities.md`, sections 2 to 6).

## 6. Personal PC only: the start-up time

The work PC skips this step: its timing is not asked for (P0-O2 Work). On the personal PC, 20 runs of `Measure-Command { uv run submeter --help }`, each time in milliseconds, then the median and the worst (P0-O2 Work 6; `docs/PLAN.md` 6.4, P0.14). The lead copies the median and the worst into `docs/STATUS.md` as the first reading for P4.5.

```powershell
Run {
  $ms = foreach ($i in 1..20) { (Measure-Command { uv run submeter --help }).TotalMilliseconds }
  for ($i = 0; $i -lt $ms.Count; $i++) { "run $($i + 1): $([math]::Round($ms[$i])) ms" }
  $sorted = @($ms | Sort-Object)
  "median of $($sorted.Count): $([math]::Round(($sorted[9] + $sorted[10]) / 2)) ms; worst: $([math]::Round($sorted[-1])) ms"
} | Out-File -Encoding utf8 "$d\startup-time.txt"
```

## 7. Defender after the probes

Events 1121 (blocked) and 1122 (audited) in the Defender Operational log since the time saved in step 2, and those that name python.exe (R126; `docs/reference/windows-priorities.md:92`). This is the query of `step1-procedure.md` step 4, unchanged except that `$start` is read from `probes-start.txt`, so that the step works in a new window too (after its setup block).

```powershell
$start = [datetime]::Parse((Get-Content "$d\probes-start.txt" | Where-Object { $_ -match '^\d{4}-\d\d-\d\dT' } | Select-Object -First 1))
Run {
  try {
    $events = @(Get-WinEvent -ErrorAction Stop -FilterHashtable @{
      LogName = "Microsoft-Windows-Windows Defender/Operational"; Id = 1121, 1122; StartTime = $start })
  } catch {
    if ($_.FullyQualifiedErrorId -notlike "NoMatchingEventsFound*") { throw }
    $events = @()
  }
  $python = @($events | Where-Object { $_.Message -match "pythonw?\.exe" })
  "since $($start.ToString("o")): $($events.Count) events with id 1121 or 1122, $($python.Count) naming python.exe"
  $python | Format-List TimeCreated, Id, Message
} | Out-File -Encoding utf8 "$d\defender-asr.txt"
```

Any event naming python.exe stops the build for a ruling (P0.3; `prompts/02-orchestration-prompt.md` section 1, stop rule 5): tell the lead now. If a standard user cannot read the log, the error is the file's content and its exit is 1 (Q4); that is a result, not a failure of the procedure, and the owner rules how the log is read.

## 8. The summary screen

On both machines, in the PowerShell window of step 1, from the repository root. Run it as it is, not through `Run` and not into a file: the screen is read, not saved.

```powershell
uv run python scripts/probes/owner_summary.py docs/review/ground-windows/probes
```

It reads only the files steps 1 to 7 wrote in `probes\` and `probes\checks\`, and writes nothing. It prints a header with the folder and the commit in `checks/0-commit.txt` (check that it is G0), then one line per item: the word, the item, the file it read and, for any word other than `pass`, `not fired`, `scheduled task` or `Run key`, the reason. It shows no name: your user, host and domain names and your home folder are replaced as step 9's name replacement replaces them. What the words mean:

- `pass`: the item holds.
- `fail`: it does not, and the reason says why. A failing check is a finding (rules for every step, above), not something to fix during this run.
- `fired` or `not fired`: probe 2's trigger (B2). `not fired` is the result that lets the build go on.
- `scheduled task` or `Run key`: probe 3's decision (B3). Neither is a failure.
- `unavailable`: the step's file cannot say (it is missing or unreadable, the step did not finish, or its lines and its exit code do not agree), or the run is not evidence (probe 2 run by an administrator, or a smoke run). Run that step again, then this one.

A reason that holds `stops the build` means: stop, and tell the lead now (probe 1's `B1: stop and ask`, probe 2's trigger that fired, or Defender events naming python.exe; `prompts/02-orchestration-prompt.md` section 1, stop rules 2, 3 and 5). A reason that says the Defender log could not be read is told to the lead for the owner's ruling on how it is read (Q4), and the build does not stop. An `integrity level` or `platform check` failure whose reason says the window is elevated means this run does not count: start again in a PowerShell started normally.

On the personal PC the screen is a check before step 9: an `unavailable` line means its step is run again before the commit. On the work PC the screen is the result: go on to the work-PC ending.

### The work-PC ending

Stop here on the work PC. Tell the lead the word on each line of the screen; the lead records them as your statement, with the date, in `docs/STATUS.md` section 5, table "Work PC results by word". Skip step 6 and step 9: make no branch, no commit and no push, and copy no file, figure or text off this machine. The files under `probes/` stay on the work PC and are never added, committed, pushed or copied off. `git status --short` now lists only the untracked folder `docs/review/ground-windows/probes/`; nothing is staged, and nothing is committed or pushed.

A request to elevate, or a block by security software or policy, on this machine too, stops the build: tell the lead, and never work round it (`prompts/02-orchestration-prompt.md` section 1, stop rules 4 and 5).

Optionally, as the last step, restore the clone, so that later work-PC runs (the check runs of `docs/PLAN.md` 6.2 step 4 at later gates) start from a clean status. These are the restore lines. They delete the work PC's output files, so run them only after you have given every word to the lead, or at the start of a restart, as step 0 says, when the earlier attempt's output is discarded. Run them from the repository root. Each one touches only the folder `docs/review/ground-windows/probes` in the working tree, and they stage, commit and push nothing. The first one runs only where git tracks that folder at this commit.

```powershell
if (git ls-files docs/review/ground-windows/probes) { git restore -- docs/review/ground-windows/probes }
git clean -f -d -- docs/review/ground-windows/probes
```

## 9. Personal PC only: read, replace the names, check, commit and push

1. Make the branch, then replace your user name, host name, domain name and home folder in every file with `<user>`, `<host>`, `<domain>` and `<home>`:

   ```powershell
   git switch -c owner/P0-O2
   uv run python scripts/probes/replace_names.py docs/review/ground-windows/probes
   ```

   It prints one line per file it changed and never prints a name. It must end `0 not scanned` and exit 0 (`$LASTEXITCODE`). A `not scanned:` line names a file it could not read as UTF-8 or UTF-16: that file was written another way. Write it again with its step, and run the line above again.

2. Read every file in `docs/review/ground-windows/probes/` and `probes/checks/` before the commit, for example with `notepad`. Read `autostart.txt`'s read-back XML especially: it holds your user name (P0-O2 Rules). Look for anything you do not want in the repository, such as the name of another program or a folder of yours, as well as the results the table below lists.

3. Stage the folder and run the name check of `docs/PLAN.md` 6.2 step 4:

   ```powershell
   git add docs/review/ground-windows/probes
   git grep --cached -n -i -F -e $env:USERNAME -e $env:COMPUTERNAME -- docs/review/ground-windows/probes
   ```

   It must print nothing. It matches inside longer words too, so read each line it prints: change every occurrence of your name to `<user>` or `<host>`, save the file, and run both lines again until it prints nothing.

4. Commit only this folder and push the branch:

   ```powershell
   git status --short          # only files under docs/review/ground-windows/probes/
   git commit -m "P0-O2: owner's evidence"
   git push origin owner/P0-O2
   ```

## The files

All under `docs/review/ground-windows/probes/`, UTF-8, each starting with `$ <command>` and ending with `exit=<code>`. The names the summary screen reads are fixed by `docs/tasks/P0-W6a-T2.md` (Uses); `startup-time.txt` is fixed by `docs/tasks/P0-O2.md` (Provides); `probes-start.txt` is this procedure's own.

| File | Step | What to read in it | Read for |
| --- | --- | --- | --- |
| `checks/0-commit.txt` | 1 | G0; only the `probes/` folder in the status | P0.2 (b) |
| `checks/0-integrity.txt` | 1 | `Medium Mandatory Level` | P0.2 (b) |
| `checks/1-sync.txt` to `checks/7-pytest.txt` | 1 | `exit=0` in each; the pytest summary line | P0.2 (b), S1 |
| `checks/8-marked.txt` | 1 | `exit=0`, or `exit=5` with deselected tests only | P0.2 (b), S1, S2 |
| `probes-start.txt` | 2 | the time step 7 searches from | P0.3 |
| `job-object-terminal.txt` | 2 | the `B1:` line and its reason; the breakaway record of step f | P0.8, B1 |
| `job-object-vscode.txt` | 2 | the same, from the VS Code terminal | P0.8, B1 |
| `job-object-claude-code.txt` | 2 | the same, from Claude Code's shell | P0.8, B1 |
| `bulk-snapshot.txt` | 3 | `running as: a standard user`; the `trigger:` line | P0.9, B2 |
| `autostart.txt` | 4 | the summary lines, any `problem:` line and the `B3:` line | P0.10, B3 |
| `platform-check.txt` | 5 | `administrator or root: False`; `FAIL` lines; `<N> results, 0 failed` | P0.2 (b) |
| `startup-time.txt` | 6 (personal PC only) | the median and the worst of 20 runs | P0.14 |
| `defender-asr.txt` | 7 | 0 events naming python.exe, or the error a standard user gets | P0.3 |
