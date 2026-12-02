# Setting up the two Windows PCs for Submeter

Written 2026-12-01 for the owner; brought up to date on 2026-12-02 for three points: the work PC's commit for step 1 (step 2.14), the test count of step 1.14, and when `UV_PYTHON` is needed (steps 1.4 and 2.7). Where the build stands is in `docs/STATUS.md`, not here.

Read it on the phone, follow it on the PC. Every step has one block to paste, what it should print, and what to do if it does not.

All blocks are for **PowerShell started normally** (Start menu, not "Run as administrator"). Windows PowerShell 5.1 and PowerShell 7 both work.

Words used here:

- **The lead**: the Claude session that runs the build and that you report to.
- **Step 1** (the plan calls it P0-O1): your first hands-on check, about 45 minutes, written up in `docs/review/ground-windows/step1-procedure.md`.
- **The seven checks**: the seven commands in `AGENTS.md` (install, two linters, three type checks, the tests).
- **CI**: the copy of the seven checks that GitHub runs on a Windows machine for every push.

## What you will have at the end

**Personal Windows 11 PC** (the machine whose results are saved and pushed):

- Git, uv and Python 3.13, installed for your user only.
- An SSH key with a passphrase, registered with your GitHub account.
- A clone at `<clone>` (this guide uses `$HOME\src\submeter`) that can fetch and push.
- The seven checks passing at commit `e17cd5b`.
- You are ready to start step 1 at its step 0. **You can do all of this now.**

**Work PC** (checked by your word only):

- Git and uv for your user only, with no prompt for an administrator.
- A clone that reads over plain HTTPS with **no key and no sign-in**, and that **cannot push or commit**.
- The seven checks tried once.
- Then step 1 at the commit the lead named for the work PC's run, `e6b2791` (step 2.14).

**Later, on both:** the three probes (the plan calls this P0-O2, about 2 hours per machine) at the end of phase 0, at a commit the lead names. Nothing more to install for it now.

## Two findings that shape this guide

1. **The repository is public.** Anyone can clone and fetch it over HTTPS without signing in. So the work PC needs no credential at all. (Checked 2026-12-01: an anonymous `git ls-remote` with credential helpers off listed every branch, and GitHub's public API reports `"visibility": "public"`.)
2. **Without one setting, uv picks Python 3.14, not 3.13.** The project says `>=3.13`; GitHub's CI asks for 3.13 and gets 3.13.13. Left alone, uv 0.11.14 downloads 3.14.5 (tested on Linux today). Step 1's clock check is written for 3.13. Steps 1.4 and 2.7 set this. It is needed at any commit that has no `.python-version` file, and unnecessary at one that has it (see 1.4).

---

# Part 1. Personal Windows 11 PC

## 1A. Tools

### 1.1 See what is already there

```powershell
whoami /groups | Select-String "Mandatory Level"; git --version; uv --version; ssh -V; $PSVersionTable.PSVersion.ToString()
```

Should print: a line with `Medium Mandatory Level`, then a version for each tool that exists, or a red "not recognized" error for each that does not.

- `High Mandatory Level`: this window is elevated. Close it and open PowerShell normally.
- `git` missing: do step 1.2. Present: skip 1.2.
- `uv` missing or not `0.11.14`: do step 1.3.
- `ssh -V` should start `OpenSSH_for_Windows_`. If `ssh` is missing, carry on: Git for Windows brings its own (see 1.6).

### 1.2 Install Git for Windows

Download "Git for Windows/x64 Setup" from the official page and run it. Accept every default.

```powershell
Start-Process "https://git-scm.com/install/windows"
```

After it finishes, open a **new** PowerShell window and run `git --version`. It should print `git version 2.` and more.

- **If Windows asks for an administrator (a UAC prompt):** the installer installs for your user alone when it runs without administrator rights, but it may ask to elevate when your account is able to. To be sure of no elevation, cancel and use the **Portable ("thumbdrive") edition** from the same page instead: run it, unpack to `$HOME\PortableGit`, then add `$HOME\PortableGit\cmd` to your PATH with the block of step 2.6.
- `winget install --id Git.Git -e --source winget` runs the same installer, so `--scope user` does not prevent the prompt.

Sources: https://git-scm.com/install/windows · https://learn.microsoft.com/en-us/windows/package-manager/winget/troubleshooting (section "Scope for specific user vs machine-wide")

### 1.3 Install uv 0.11.14

uv is the tool that installs Python and the project's packages. CI uses version 0.11.14, so use the same.

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/0.11.14/install.ps1 | iex"
```

Should print `downloading uv 0.11.14`, `installing to C:\Users\<user>\.local\bin`, the three files `uv.exe`, `uvx.exe`, `uvw.exe`, and `everything's installed!`.

Then open a **new** PowerShell window and run `uv --version`. It should print `uv 0.11.14 (` and more.

- It puts three files in `%USERPROFILE%\.local\bin` and adds that folder to your own PATH. It does not ask for an administrator.
- `-ExecutionPolicy ByPass` applies to that one command only. Nothing is changed on the PC.
- Error "PowerShell requires an execution policy in [Unrestricted, RemoteSigned, Bypass]": run `Get-ExecutionPolicy -List`. If the top two rows (`MachinePolicy`, `UserPolicy`) are `Undefined`, run `Set-ExecutionPolicy RemoteSigned -Scope CurrentUser` (no administrator needed) and try again.
- Do not run `uv self update`: it would leave 0.11.14.

Sources: https://docs.astral.sh/uv/getting-started/installation/ · https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_execution_policies

### 1.4 Tell uv to use Python 3.13, its own copy

```powershell
setx UV_PYTHON 3.13; setx UV_PYTHON_PREFERENCE only-managed
```

Should print `SUCCESS: Specified value was saved.` twice.

Open a **new** PowerShell window (the settings reach new windows only) and type `"$env:UV_PYTHON $env:UV_PYTHON_PREFERENCE"` with the quotes. It should print `3.13 only-managed`.

- `UV_PYTHON=3.13`: use Python 3.13. With uv 0.11.14 that means 3.13.13, the same as CI.
- `UV_PYTHON_PREFERENCE=only-managed`: use the Python that uv downloads into your user folder, never one already on the PC. CI sets the same.
- `UV_PYTHON` is needed at any commit that has no `.python-version` file. `e17cd5b` (this part, and step 1 on this PC) and `e6b2791` (the work PC's step 1, step 2.14) have none. A task of the build adds that file, holding `3.13`; on 2026-12-02 it is built but not merged. At a commit that has the file, uv takes 3.13 from it and `UV_PYTHON` is unnecessary; left set, it asks for the same 3.13. In the clone, `Test-Path .python-version` prints `True` if the commit you are on has the file and `False` if not.
- You do not install Python yourself. uv downloads it the first time (step 1.13).
- These are settings for your user only. To remove them later: `reg delete HKCU\Environment /v UV_PYTHON /f` and the same for `UV_PYTHON_PREFERENCE`.

Source: `.github/workflows/ci.yml` in the repository · https://docs.astral.sh/uv/concepts/python-versions/

## 1B. The SSH key

**Is SSH needed here at all?** Honestly, no. The repository is public, so cloning and fetching need nothing, and Git for Windows ships Git Credential Manager: on the first `git push` over HTTPS it opens the browser, you sign in to GitHub once, and Windows stores a token. That is less setup than SSH. You asked for SSH, so SSH is the route below; if you change your mind, skip 1B, clone with the HTTPS address (the one in step 2.8), and sign in when the first push asks. (https://docs.github.com/en/get-started/git-basics/caching-your-github-credentials-in-git)

### 1.5 Check for a key you already have

```powershell
Get-ChildItem "$HOME\.ssh" -ErrorAction SilentlyContinue | Select-Object Name
```

Should print nothing (no folder yet), or a list of files.

- If `id_ed25519` and `id_ed25519.pub` are listed and you know the passphrase, you can reuse them: skip to 1.7.
- If they are listed and you do not want to reuse them, do **not** overwrite: in 1.6 add `-f "$HOME\.ssh\id_ed25519_github"` and use that name in later steps.

### 1.6 Make the key

```powershell
ssh-keygen -t ed25519 -C "<key comment>"
```

`<key comment>` is a label for you, for example the PC's nickname. It asks three things:

1. `Enter file in which to save the key (C:\Users\<user>/.ssh/id_ed25519):` press Enter.
2. `Enter passphrase (empty for no passphrase):` type a passphrase. Nothing shows as you type.
3. `Enter same passphrase again:` type it again.

Should print `Your identification has been saved in ...id_ed25519`, `Your public key has been saved in ...id_ed25519.pub`, and a line `SHA256:... <key comment>`.

- `ssh-keygen` not recognized: use the one that comes with Git. Put this in front of the command: `& "$(Split-Path (Split-Path (Get-Command git).Source))\usr\bin\ssh-keygen.exe"` and keep the same arguments.
- Use a passphrase. The private file `id_ed25519` is as good as a password; never copy it anywhere.

Sources: https://docs.github.com/en/authentication/connecting-to-github-with-ssh/generating-a-new-ssh-key-and-adding-it-to-the-ssh-agent?platform=windows · https://learn.microsoft.com/en-us/windows-server/administration/openssh/openssh_keymanagement

### 1.7 Give GitHub the public half

```powershell
Get-Content "$HOME\.ssh\id_ed25519.pub" | Set-Clipboard; ssh-keygen -lf "$HOME\.ssh\id_ed25519.pub"
```

Should print one line: `256 SHA256:... <key comment> (ED25519)`. The public key is now on the clipboard.

In the browser, signed in to GitHub: profile picture, **Settings**, **SSH and GPG keys**, **New SSH key**. Title: anything. Key type: **Authentication Key**. Paste. **Add SSH key**. GitHub may ask for your password or passkey.

The key now listed on that page should show the same `SHA256:...` as the line above.

Source: https://docs.github.com/en/authentication/connecting-to-github-with-ssh/adding-a-new-ssh-key-to-your-github-account?platform=windows

### 1.8 Test it, and check GitHub's own fingerprint

```powershell
ssh -T git@github.com
```

The first time it prints: `The authenticity of host 'github.com (...)' can't be established.` then `ED25519 key fingerprint is SHA256:...` and asks `Are you sure you want to continue connecting (yes/no/[fingerprint])?`

**Do not just type yes.** Open GitHub's page of fingerprints on the phone and compare:
https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/githubs-ssh-key-fingerprints

On 2026-12-01 that page, GitHub's API (`https://api.github.com/meta`) and a live scan of github.com all gave this Ed25519 fingerprint: `SHA256:+DiY3wvvV6TuJJhbpZisF/zLDA0zPMSvHdkr4UvCOqU`. The page is the authority, not this file. If it matches, type `yes`. If it does not match, type `no` and stop. (You can also paste the fingerprint from GitHub's page as your answer: ssh then goes on only if it matches.)

Then it asks `Enter passphrase for key '...id_ed25519':` and should print:

`Hi <your GitHub user name>! You've successfully authenticated, but GitHub does not provide shell access.`

That message, with your user name in it, is success. (The command's exit code is 1. That is normal.)

- `Permission denied (publickey)`: the key is not on your account, or a different key was offered. Run `ssh -vT git@github.com` and look for `Offering public key`. https://docs.github.com/en/authentication/troubleshooting-ssh/error-permission-denied-publickey
- `Connection timed out` or `Connection refused` on port 22: do step 1.9.

Source: https://docs.github.com/en/authentication/connecting-to-github-with-ssh/testing-your-ssh-connection

### 1.9 Only if port 22 is blocked: use port 443

Some networks block SSH's port. GitHub also answers SSH on the HTTPS port, at `ssh.github.com`.

```powershell
Add-Content -Encoding ascii -Path "$HOME\.ssh\config" -Value "`nHost github.com`n    Hostname ssh.github.com`n    Port 443`n    User git"
```

Prints nothing. Then run `ssh -T git@github.com` again. It asks about a new host, `[ssh.github.com]:443`: compare the fingerprint with the same GitHub page (it is the same key), then expect the same `Hi <your GitHub user name>!` line.

- Keep `-Encoding ascii`. A file saved by Windows PowerShell as "utf8" starts with a hidden mark that makes ssh say `Bad configuration option`.
- After this, the normal address `git@github.com:...` goes through port 443 by itself. No other change.

Source: https://docs.github.com/en/authentication/troubleshooting-ssh/using-ssh-over-the-https-port

### 1.10 Passphrase handling: use no agent

An "agent" is a helper that remembers the unlocked key so you type the passphrase once. Your choices on Windows:

| Choice | Needs an administrator? | Notes |
| --- | --- | --- |
| **No agent: type the passphrase each time (recommended)** | No | Nothing to set up. You will type it about three times in step 1: clone, fetch, push. |
| Git for Windows' own agent | No | Works inside Git Bash only (GitHub's "auto-launching ssh-agent" script in `~/.profile`). Step 1 runs in PowerShell, so it does not help there. |
| Windows' `ssh-agent` service | **Yes** | Disabled by default; turning it on must be done "as an administrator" (Microsoft's words). Not this route. |
| A password manager's SSH agent, or a hardware key | No | Fine if you already use one. Not needed. |

Sources: https://learn.microsoft.com/en-us/windows-server/administration/openssh/openssh_keymanagement · https://docs.github.com/en/authentication/connecting-to-github-with-ssh/working-with-ssh-key-passphrases

## 1C. The clone

### 1.11 Clone over SSH

```powershell
git clone git@github.com:therealestmatthew/submeter-pc-monitor.git "$HOME\src\submeter"; cd "$HOME\src\submeter"; git config core.longpaths true; git remote -v
```

It asks for the passphrase once. Should end with two lines:

`origin  git@github.com:therealestmatthew/submeter-pc-monitor.git (fetch)` and the same with `(push)`.

- **Already have an HTTPS clone?** Do not clone again. In it, run `git remote set-url origin git@github.com:therealestmatthew/submeter-pc-monitor.git` and then `git remote -v`. (https://docs.github.com/en/get-started/git-basics/managing-remote-repositories)
- Keep the clone out of OneDrive. `$env:OneDrive` prints your OneDrive folder; `$HOME\src` is not inside it.
- `core.longpaths true` is a setting of this clone only (the project's README asks for it on Windows).
- A note for the lead, not a problem for step 1: `CLAUDE.md` names the HTTPS address as `origin` and tells a Claude session to stop if it differs. No Claude session runs in this clone, so nothing checks it. If you would rather keep the address as written, leave the clone on HTTPS and send only pushes over SSH: `git remote set-url --push origin git@github.com:therealestmatthew/submeter-pc-monitor.git`.

### 1.12 Check which ssh Git uses, and set your name for commits

```powershell
git config --show-origin --get-all core.sshCommand; "GIT_SSH=[$env:GIT_SSH] GIT_SSH_COMMAND=[$env:GIT_SSH_COMMAND]"; git ls-remote origin HEAD; git log -1 --format="last commit by: %an <%ae>" origin/main
```

Should print: `GIT_SSH=[] GIT_SSH_COMMAND=[]` (and no `core.sshCommand` line before it), then after the passphrase one line `<40 characters>  HEAD`, then the name and address the existing commits use.

What this tells you: there are two ssh programs on the PC. `ssh` typed in PowerShell is Windows' own (`C:\Windows\System32\OpenSSH\ssh.exe`). Git for Windows uses the one it ships (`<Git folder>\usr\bin\ssh.exe`) unless told otherwise. Both read the same folder `$HOME\.ssh`, so with no agent they behave the same, and `git ls-remote` working proves Git's one works. Git picks in this order: `GIT_SSH_COMMAND`, then `core.sshCommand`, then `GIT_SSH`, then its own.

- If `git ls-remote` fails with `Permission denied (publickey)` although 1.8 worked, make Git use Windows' ssh: `git config --global core.sshCommand "C:/Windows/System32/OpenSSH/ssh.exe"`.
- Step 1 ends with a commit. If this PC has no Git identity yet, set one in this clone, the same as the line just printed: `git config user.name "<your name>"` and `git config user.email "<your commit email>"`.

Sources: https://git-scm.com/docs/git-config (core.sshCommand) · https://docs.github.com/en/authentication/connecting-to-github-with-ssh/generating-a-new-ssh-key-and-adding-it-to-the-ssh-agent?platform=windows

## 1D. The seven checks

### 1.13 Go to the commit and install

```powershell
git switch --detach e17cd5b; git rev-parse HEAD; git status --short; uv sync --locked
```

Should print `HEAD is now at e17cd5b` and the commit's title, then `e17cd5b551edda526d4af873d2f547ea9a97f704`, nothing for the status, then from uv: `Using CPython 3.13.13`, `Creating virtual environment at: .venv`, and `Installed 27 packages`.

- `e17cd5b` is the commit the personal PC runs step 1 at ("detached" means you are looking at that exact commit, not at a branch).
- `Using CPython 3.14.x`: the settings of 1.4 did not reach this window. Open a new one, check 1.4's second block, run `uv sync --locked` again. uv rebuilds `.venv` by itself.
- `--locked` means "install exactly what `uv.lock` says, and fail instead of changing that file". CI and step 1 both use it.
- The first run is slow: uv downloads Python (about 21 MB) and the packages, and antivirus scans each new file. Do not add an antivirus exclusion.

### 1.14 Run the other six

```powershell
uv run ruff check; uv run ruff format --check; uv run mypy src tests; uv run mypy --platform win32 src tests; uv run mypy --platform linux src tests; uv run pytest -rsxX
```

At `e17cd5b`, GitHub's Windows machine printed (run 46148834972, read 2026-12-01):

| Check | A pass prints |
| --- | --- |
| `ruff check` | `All checks passed!` |
| `ruff format --check` | `158 files already formatted` |
| each of the three `mypy` | `Success: no issues found in 35 source files` |
| `pytest` | `73 passed, 2 skipped, 1 xfailed` |

The three that are not "passed" are normal on Windows:

- **2 skipped**: tests that only make sense on Linux. At `e17cd5b`: `tests\test_analysis.py:39` (`time.tzset exists only on POSIX`) and `tests\test_files.py:101` (`permission bits mean nothing on Windows`).
- **1 xfailed** ("expected failure": a known gap, written down as a test so it cannot be forgotten): `test_a_group_polling_never_saw_reports_its_io_and_memory_unavailable`.

**The counts grow with every commit**, so always compare with the CI run of the commit you are on. The table holds for `e17cd5b` only; at any other commit the numbers differ, and the `pytest` summary line should show no `failed` and no `error`. To find a commit's run on the phone, signed in to GitHub:

1. Open `https://github.com/therealestmatthew/submeter-pc-monitor/commit/<commit>`.
2. Tap the green tick beside the commit's title, then **Details** next to `checks-windows`.
3. Open the step **pytest** and read its last line.

(https://docs.github.com/en/actions/how-tos/monitor-workflows/use-workflow-run-logs. GitHub deletes these logs after about 90 days.)

**If a check fails here:** do not fix it. Your PC is the first real Windows PC these checks have run on, and a failure is a finding. Note which check and tell the lead. Step 1 saves the same seven outputs anyway.

### 1.15 Line endings: nothing to set

```powershell
git ls-files --eol | Select-String "w/crlf"; git status --short
```

Should print nothing at all.

The repository's `.gitattributes` holds `* text=auto eol=lf`, which makes Git check every text file out with Linux line endings whatever `core.autocrlf` says. So **do not set `core.autocrlf`**; the Git installer's default is fine. (https://git-scm.com/docs/gitattributes)

## 1E. Start step 1

### 1.16 Open the procedure and begin at its step 0

```powershell
notepad docs\review\ground-windows\step1-procedure.md
```

Or read it on the phone: https://github.com/therealestmatthew/submeter-pc-monitor/blob/e17cd5b/docs/review/ground-windows/step1-procedure.md

Use the procedure **as it is at `e17cd5b`** (the file you just opened is that version). In its step 0:

- `<your clone>` is `$HOME\src\submeter`.
- `<the P0-W1 integration commit>` is `e17cd5b`.
- `git status --short` must print nothing. It will: `.venv` and the tool caches are ignored.

Start a **new** PowerShell window, started normally, and paste its blocks in order into that one window. About 45 minutes; in its step 8 the PC sleeps for 2 minutes.

### 1.17 The push at the end: where the SSH key is used

The procedure's last step (its step 11) makes a branch, commits only the results folder and pushes:

```powershell
git push origin owner/P0-O1
```

It asks for the passphrase. Should print a line ending `* [new branch]      owner/P0-O1 -> owner/P0-O1`.

- This push is the one place step 1 needs write access. The same happens at the end of each later owner task (`owner/P0-O2`, and so on).
- GitHub prints a link to "Create a pull request". Do not open one. The lead reviews and merges the branch.
- `LF will be replaced by CRLF` or `CRLF will be replaced by LF` warnings at `git add` are normal: PowerShell writes Windows line endings and Git stores Linux ones.
- **If the push is refused, stop and tell the lead** (it is one of the build's stop rules). Do not force it.
- Everything the procedure says before the push still applies: read every file, run the name replacement, and the name check must print nothing.

---

# Part 2. Work PC

## 2A. What is different, and why

| | Personal PC | Work PC |
| --- | --- | --- |
| Results | Saved, committed, pushed | Read on screen, told to the lead in one word each |
| GitHub access | SSH key, can push | Anonymous HTTPS, **no key, no sign-in, cannot push** |
| Commits | One branch per owner task | **None, ever** |
| A request for an administrator | Your decision while installing the tools of Part 1; during step 1 and every later owner task, **stop** | **Stop** |
| A block or prompt from security software | Your decision while installing the tools of Part 1; during step 1 and every later owner task, **stop** | **Stop** |
| When | Now | Setup, then the run at the commit the lead named (2.14) |

Your rule, in your words: "I will not commit or push anything to a non ECR from my work PC". Nothing below commits, pushes, signs in, or copies anything off the PC.

> **The two stop rules for this PC.** If any step asks for an administrator (a UAC prompt, "Run as administrator", a request for an admin password): **answer No and stop.** If security software or company policy blocks or questions a step (a Defender, SmartScreen, AppLocker or "blocked by your organization" message, a quarantined file, a blocked download): **stop.** Do not click through, do not retry another way, do not look for a way round. Tell the lead what happened in your own words. Steps where this is most likely are marked **(stop point)**.

### Why anonymous HTTPS

| Route | Can it push? | What sits on the work PC | Verdict |
| --- | --- | --- | --- |
| **(a) Anonymous HTTPS** (the repository is public) | No: GitHub refuses a push with no sign-in | Nothing | **Recommended** |
| (b) A read-only "deploy key" for this one repository | No: GitHub refuses writes from a read-only key | A private key file | Only if the repository is ever made private. See 2F |
| (c) Your own account key | **Yes** | A key to your whole account | Do not use |

## 2B. Look first

### 2.1 What is already there, and what policy says

```powershell
whoami /groups | Select-String "Mandatory Level"; $ExecutionContext.SessionState.LanguageMode; git --version; uv --version; winget --version
```

Should print `Medium Mandatory Level`, then `FullLanguage`, then a version or a "not recognized" error for each tool. This step only reads.

- `ConstrainedLanguage` instead of `FullLanguage`: the company restricts PowerShell. Step 1's own setup block will not run in that mode. **Stop and tell the lead.**
- Claude Code is on this PC and it needs Git for Windows, so `git` is probably there already. If it is, skip 2.4.
- `uv` already there with another version than `0.11.14`: tell the lead before the run; do not replace a company-installed copy.

Source: https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_language_modes

### 2.2 Can this PC reach GitHub? (stop point)

```powershell
(Test-NetConnection github.com -Port 443).TcpTestSucceeded
```

Should print `True`.

- `False` does not always mean blocked: a company proxy can carry web traffic while a direct test fails. The real test is 2.8, which uses Git itself.
- Port 22 (SSH) does not matter on this PC. Nothing here uses it. If you are curious, the same line with `-Port 22` tells you; a `False` there needs no action.
- If the browser shows a company block page for `github.com`: **stop and tell the lead.** Do not use a phone hotspot, a VPN or a proxy of your own to get round it.

Source: https://learn.microsoft.com/en-us/powershell/module/nettcpip/test-netconnection

### 2.3 Is there already a GitHub sign-in on this PC?

```powershell
git config --show-origin --get-all credential.helper; cmdkey /list | Select-String -SimpleMatch "github"; Test-Path "$HOME\.ssh"; git config --show-origin --get core.hooksPath
```

Reads only. Skip it if `git` is not installed yet and come back after 2.4.

- Any `github` line from `cmdkey`, or `True` for `.ssh`: this PC already holds something that could sign in to GitHub. That is why the guard in 2D matters even though the clone itself uses no sign-in. Remove nothing.
- A `core.hooksPath` line: this PC keeps Git hooks somewhere else, and the guard of step 2.10 would be ignored. Tell the lead before going on.

## 2C. Tools, for your user only

### 2.4 Git, only if 2.1 showed it missing (stop point)

First choice: your company's software portal (Company Portal or Software Center), if it offers Git. That is the approved source.

Otherwise use the **Portable ("thumbdrive") edition**, which is an archive that unpacks into a folder and installs nothing:

```powershell
Start-Process "https://git-scm.com/install/windows"
```

Download "Git for Windows/x64 Portable", run it, and unpack to `C:\Users\<user>\PortableGit`. Then do step 2.6 with `$HOME\PortableGit\cmd` as the folder.

- **Stop point.** The download may be blocked, or running it may raise a SmartScreen or policy message: **stop.**
- Do not use the normal "Setup" installer or `winget install Git.Git` here: both can ask to elevate, and on this PC that is a stop.

### 2.5 uv 0.11.14 from its release archive (stop point)

In the browser, open https://github.com/astral-sh/uv/releases/tag/0.11.14 and download `uv-x86_64-pc-windows-msvc.zip` to Downloads. Then check the file and unpack it:

```powershell
$zip = "$HOME\Downloads\uv-x86_64-pc-windows-msvc.zip"; (Get-FileHash $zip -Algorithm SHA256).Hash; New-Item -ItemType Directory -Force "$HOME\.local\bin" | Out-Null; Expand-Archive $zip -DestinationPath "$HOME\.local\bin"; Get-ChildItem "$HOME\.local\bin" | Select-Object Name
```

Should print the hash, then `uv.exe`, `uvw.exe`, `uvx.exe`.

The hash must equal the one in the file `uv-x86_64-pc-windows-msvc.zip.sha256` on the same release page. On 2026-12-01 that was `52BA5D19409AAA688A8A1A6EC8DFB6A4817230D20186E75F4006105C3E39A846` (capital or small letters do not matter). If it differs, delete the zip and stop.

- Why not the one-line installer of Part 1 here: it downloads a script and runs it with the execution policy bypassed. That works, but it is the pattern company security tools watch for. Downloading an archive in the browser and unpacking it is quieter and does the same thing.
- Alternative if you prefer it and `winget` works on this PC: `winget install --id astral-sh.uv -e --version 0.11.14 --source winget`, then skip 2.6. **Stop point:** if it wants to install anything else first, or asks to elevate, stop.

Source: https://docs.astral.sh/uv/getting-started/installation/ (GitHub Releases)

### 2.6 Put the folder on your own PATH (stop point)

PATH is the list of folders Windows searches for a program. This adds one folder to your user's list only. If you unpacked Portable Git in 2.4, run it a second time with `$dir = "$HOME\PortableGit\cmd"`.

```powershell
$dir = "$HOME\.local\bin"; $p = [Environment]::GetEnvironmentVariable("Path", "User"); if (($p -split ";") -notcontains $dir) { [Environment]::SetEnvironmentVariable("Path", "$p;$dir".TrimStart(";"), "User") }
```

Prints nothing. Open a **new** PowerShell window and run `uv --version`: it should print `uv 0.11.14 (` and more.

- **Stop point.** `uv --version` blocked ("This app has been blocked by your system administrator", or the file disappears): the company does not allow programs to run from your user folder. **Stop and tell the lead.** This matters for the whole project, because uv puts Python and the test tools in your user folder too.

### 2.7 Tell uv to use Python 3.13, its own copy

```powershell
setx UV_PYTHON 3.13; setx UV_PYTHON_PREFERENCE only-managed
```

Should print `SUCCESS: Specified value was saved.` twice. Open a **new** window; `"$env:UV_PYTHON $env:UV_PYTHON_PREFERENCE"` should print `3.13 only-managed`. Same reasons as step 1.4, and needed at the same commits: those with no `.python-version` file, `e6b2791` among them.

## 2D. The clone that cannot push

### 2.8 Clone over HTTPS, with no sign-in (stop point)

```powershell
git clone https://github.com/therealestmatthew/submeter-pc-monitor.git "$HOME\src\submeter"; cd "$HOME\src\submeter"; git config core.longpaths true; git remote -v
```

Should end with `origin  https://github.com/therealestmatthew/submeter-pc-monitor.git (fetch)` and the same with `(push)`. **It must not ask you to sign in.**

- **Stop point.** A sign-in window or a user-name prompt appears: cancel it. A public repository never needs one, so something is off. Tell the lead.
- **Stop point.** `SSL certificate problem` or `unable to get local issuer certificate`: the company inspects encrypted traffic. **Stop and tell the lead.** Never turn certificate checking off.
- **Stop point.** `Could not resolve host`, `Connection timed out`, `403`, or a company block page in the error: GitHub is blocked. **Stop and tell the lead.**
- Keep the clone out of OneDrive, so that nothing in it is synced anywhere. `$env:OneDrive` and `$env:OneDriveCommercial` print the synced folders; `$HOME\src` should not be inside either.
- Do not set `user.name` or `user.email` here. This clone never commits.

### 2.9 Guard 1: take away the push address

```powershell
git remote set-url --push origin DISABLED; git remote -v
```

Should print two lines:

- `origin  https://github.com/therealestmatthew/submeter-pc-monitor.git (fetch)`
- `origin  DISABLED (push)`

Fetching still works. A `git push` now has nowhere to go.

Source: https://git-scm.com/docs/git-remote (`set-url --push`)

### 2.10 Guard 2: refuse every push and every commit in this clone

Git runs a small script, a "hook", before each push and each commit. These two always say no.

```powershell
$no = "#!/bin/sh`necho 'Refused: nothing is committed or pushed from this PC.' >&2`nexit 1`n"; Set-Content -Path .git\hooks\pre-push -Value $no -Encoding ascii -NoNewline; Set-Content -Path .git\hooks\pre-commit -Value $no -Encoding ascii -NoNewline
```

Prints nothing. Run it from the clone's top folder. The two files live inside `.git`, so `git status` does not see them and they are never part of the project.

Source: https://git-scm.com/docs/githooks (pre-push, pre-commit)

### 2.11 Check both guards

```powershell
git remote get-url --push origin; Get-Content .git\hooks\pre-push, .git\hooks\pre-commit; git status --short
```

Should print `DISABLED`, then the three lines of the script twice (`#!/bin/sh`, the `echo` line, `exit 1`), then nothing for the status.

- These guards stop accidents. `--no-verify` or typing a full address by hand would get past them, and then only the missing sign-in stops a push. So: never type `git push` or `git commit` on this PC, apart from the optional test below.
- If you ever delete and re-clone, do 2.9 to 2.11 again. The guards belong to the folder, not to the PC.

### 2.12 Optional: see the guards refuse

This contacts nothing: the first target is the word DISABLED and the second is this same folder, and `--dry-run` sends nothing either way. Skip it if you would rather not type `git push` on this PC at all; 2.11 is enough.

```powershell
git push --dry-run origin HEAD; git push --dry-run . HEAD:refs/heads/guard-test
```

Expected: first `fatal: 'DISABLED' does not appear to be a git repository`; second the line `Refused: nothing is committed or pushed from this PC.` and `error: failed to push some refs`.

- If the second prints `* [new branch]` instead of `Refused`, the hook is not running. Nothing was pushed or created (it was a dry run). Check 2.3's `core.hooksPath` line and tell the lead.

## 2E. The seven checks, then step 1

### 2.13 Install and run the checks (stop point)

```powershell
git rev-parse --short HEAD; uv sync --locked; uv run ruff check; uv run ruff format --check; uv run mypy src tests; uv run mypy --platform win32 src tests; uv run mypy --platform linux src tests; uv run pytest -rsxX
```

Should print the commit you are on, then `Using CPython 3.13.13` and `Installed 27 packages`, then the same kind of pass lines as the table in step 1.14. For the numbers, look up the CI run of **that commit** on the phone (the three taps under 1.14), not on this PC.

- **Stop point.** This is the first time Python and the test tools run on this PC. uv downloads Python from GitHub and packages from `pypi.org` and `files.pythonhosted.org`, and creates small `.exe` launchers under `.venv\Scripts`. Any block, quarantine or prompt: **stop and tell the lead.**
- **Stop point.** `invalid peer certificate` from uv is the same traffic-inspection case as in 2.8. Stop; do not switch certificate checks off.
- A check that simply fails (red text from ruff, mypy or pytest, no security message) is not a stop. Tell the lead which check, as "pass" or "fail".
- Tell the lead in your own words. Copy no output, file or figure off this PC.

### 2.14 Step 1 on this PC, at the commit the lead named

The work PC's run of step 1 needed a summary screen that shows each result as one word. It is built and merged (task P0-W3-T4), and **the lead has named the commit** for this run: `e6b2791c1d3da17b4c3d1ddb8bce3b5c8c62eb74` (`docs/STATUS.md`, the P0-O1 row of section 3.1). On this PC:

```powershell
cd "$HOME\src\submeter"; git fetch origin; git switch --detach e6b2791c1d3da17b4c3d1ddb8bce3b5c8c62eb74; notepad docs\review\ground-windows\step1-procedure.md
```

Follow the procedure **as it is at that commit**, on its work-PC path: steps 0 to 11, ending at the summary screen of its step 11 and the "work-PC ending" after it. Do not use the `e17cd5b` version from Part 1 here: it ends with a commit and a push.

- In its step 0, `<your clone>` is `$HOME\src\submeter` and `<the commit for this machine>` is `e6b2791c1d3da17b4c3d1ddb8bce3b5c8c62eb74`. On a first run `git status --short` must print nothing. Paste the block marked "Work PC only" once, at the start of the run, before the setup block.
- In its step 11, check that the commit in the screen's header (the first 12 digits) is `e6b2791c1d3d`.
- You read the screen and tell the lead one word per line. Do not run its step 12. No branch, no commit, no push, nothing copied off the PC.
- The two stop rules apply to every step of the run.

Later, at the end of phase 0, the lead names one more commit for the three probes (P0-O2), on both PCs.

## 2F. Only if the repository is ever made private

Then anonymous HTTPS stops working and this PC needs a way to read. Use a **read-only deploy key**: a key that opens this one repository and nothing else, and that GitHub refuses writes from. Tell the lead first; in short:

1. On the work PC: `ssh-keygen -t ed25519 -f "$HOME\.ssh\submeter_readonly" -C "<label>"`, with a passphrase.
2. On GitHub: the repository's **Settings**, **Deploy keys**, **Add deploy key**; paste the contents of `submeter_readonly.pub`; **leave "Allow write access" unticked.**
3. In `$HOME\.ssh\config` add a host entry that uses only that key (`IdentityFile`, `IdentitiesOnly yes`), and set the clone's fetch address to it. Keep guards 2.9 to 2.11.

Never put your own account's key on this PC.

Source: https://docs.github.com/en/authentication/connecting-to-github-with-ssh/managing-deploy-keys ("Deploy keys are read-only by default")

---

# Troubleshooting

| What you see | Where | What it means, what to do |
| --- | --- | --- |
| `'uv' is not recognized` or `'git' is not recognized` | both | PATH reaches new windows only. Open a new PowerShell window. |
| `Using CPython 3.14.x` | both | `UV_PYTHON` is not set in this window. New window, check step 1.4 or 2.7, run `uv sync --locked` again. |
| `The lockfile at uv.lock needs to be updated` | both | You are on an unexpected commit, or uv is not 0.11.14. Do not drop `--locked`. Check `git rev-parse HEAD` and `uv --version`; tell the lead. |
| `running scripts is disabled on this system` | personal | Execution policy. See the notes under step 1.3. On the work PC this is policy: stop. |
| `ssh: connect to host github.com port 22: Connection timed out` | personal | Port 22 is blocked on this network. Step 1.9. |
| `Permission denied (publickey)` | personal | Key not on your GitHub account, or another key offered. `ssh -vT git@github.com`; see the link under 1.8. |
| `ssh -T` works but `git fetch` says `Permission denied` | personal | The two ssh programs disagree. Set `core.sshCommand` as in step 1.12. |
| `WARNING: REMOTE HOST IDENTIFICATION HAS CHANGED` | personal | Do not delete anything yet. Compare with GitHub's fingerprint page. If the page shows a new key, follow GitHub's instructions there; if not, stop: the network is interfering. |
| `Bad configuration option` or `Bad owner or permissions` on `.ssh/config` | personal | The file has a hidden mark or loose permissions. Delete it and redo step 1.9 exactly as written. |
| `Author identity unknown` at `git commit` | personal | Set the name and address in the clone (step 1.12). |
| Push refused (`rejected`, `GH007`, `permission denied`) | personal | Stop and tell the lead. Do not force. |
| `LF will be replaced by CRLF`, or the reverse, at `git add` | personal | Normal. See step 1.17. |
| A different number of tests than CI | both | First check you compared with the CI run of the same commit. If so, it is a finding: tell the lead, fix nothing. |
| `git status --short` lists files after the checks | both | It should be empty. Tell the lead which files (on the work PC: in your own words). |
| A UAC prompt (a request for an administrator) | both | Personal PC: your call while installing the tools of Part 1; Portable Git and the uv installer avoid it. During step 1 or a later owner task, the procedure's stop rules apply on the personal PC too: answer No, **stop and tell the lead.** **Work PC: answer No and stop.** |
| Defender, SmartScreen, AppLocker, "blocked by your organization", a file that vanishes | both | Personal PC: your call while installing the tools of Part 1. During step 1 or a later owner task, the procedure's stop rules apply on the personal PC too: a Defender or attack surface reduction event naming python.exe, a quarantined file or a block by policy means **stop, tell the lead, and never work round it** (`docs/tasks/P0-O1.md`, Work items 5 and 9). **Work PC: stop.** On either, never add an exclusion: that needs an administrator and changes the PC's security settings. |
| `SSL certificate problem` (git) or `invalid peer certificate` (uv) | work | **Stop.** The company inspects encrypted traffic. Never switch checking off. Git and uv each have a setting to trust the certificates Windows already trusts (`http.sslBackend schannel`; `UV_SYSTEM_CERTS`), but whether to use them on this PC is for you and the lead to decide, not something to try on the spot. |
| Everything is slow the first time | both | Antivirus scans the new Python folder and every small file the tests write. Later runs are faster. |

# To verify on the machine

Nothing in this guide was run on Windows: it was written on Linux from the repository, the CI logs and the vendors' documentation. These are the points only your PCs can confirm.

**Personal PC**

1. Whether your account is an administrator-capable one. The cards say "the signed-in standard user". Step 1 only proves that the window is not elevated. To see: `whoami /groups | Select-String "S-1-5-32-544"` prints a line if your account belongs to Administrators. If it does, tell the lead before you push the results. On 2026-12-02 you answered that the personal PC's account is an administrator account, run without elevation; `docs/STATUS.md` section 7.16 says what follows from it.
2. Whether the Git installer raises a UAC prompt for your account (step 1.2).
3. That `ssh -V` exists (Windows 11 normally ships the OpenSSH client; installing it when missing needs an administrator, so use Git's own instead).
4. That port 22 is open on your network (step 1.8), else step 1.9.
5. That Git's own ssh asks for the passphrase in the PowerShell window (step 1.12).
6. That uv 0.11.14 with `UV_PYTHON=3.13` gives `CPython 3.13.13` on Windows. It does on GitHub's Windows machine and on Linux.
7. The seven checks themselves. They have passed on GitHub's Windows machine, which runs as an administrator; they have never run on a real PC as a normal user. That is what step 1 is for.
8. That `git ls-files --eol` shows no `w/crlf` (step 1.15).
9. That the PC is x64. For Windows on ARM, take the ARM64 downloads; the packages in `uv.lock` have ARM64 builds for the ones I spot-checked, but the checks have never run there.

**Work PC**

10. Everything in Part 2. In particular: whether programs may run from your user folder at all (2.5, 2.13), whether GitHub, `pypi.org` and `files.pythonhosted.org` are reachable (2.2, 2.8, 2.13), whether traffic is inspected, and whether PowerShell is in `FullLanguage` mode (2.1).
11. The guard messages of step 2.12. I could not run the two dry-run commands here; the expected lines are Git's standard messages, and that the hook also runs on a dry run is from reading how Git works, not from a test.
12. Whether a `core.hooksPath` set by the company overrides the hooks (2.3).
13. Which Git version is already installed. `git switch` needs 2.23 or newer.

# What was checked, and how

| Claim | How it was checked (2026-12-01) |
| --- | --- |
| The repository is public | `GIT_TERMINAL_PROMPT=0 git -c credential.helper= ls-remote <origin>` from outside the repository, with empty global and system config: exit 0, all branches listed. `api.github.com` without a token: `"private": false`, `"visibility": "public"` |
| CI's recipe | `.github/workflows/ci.yml`: Windows runner, uv `0.11.14`, `python-version: "3.13"`, `UV_PYTHON_PREFERENCE: only-managed`, `uv sync --locked`, then the six commands |
| CI's output at `e17cd5b` | Read from the log of run 46148834972, job `checks-windows` (read again on 2026-12-02) |
| `.python-version` makes `UV_PYTHON` unnecessary | 2026-12-02: `git ls-tree` shows no `.python-version` at `e17cd5b` or `e6b2791`. `uv sync --dry-run` with uv 0.11.14 on Linux, `UV_PYTHON` unset, in an empty test project with `requires-python = ">=3.13"`: `Using CPython 3.13.13` with a `.python-version` holding `3.13`, `Using CPython 3.14.5` without |
| uv picks 3.14.5 without `UV_PYTHON`, 3.13.13 with `UV_PYTHON=3.13` | `uv sync --dry-run` with uv 0.11.14 on Linux, in an empty test project with `requires-python = ">=3.13"`. The build machine's own `.venv` is also on 3.14.5 |
| The uv installer needs no administrator | Read `install.ps1` for 0.11.14: it writes to `$HOME\.local\bin` and to `HKEY_CURRENT_USER\Environment` only |
| The Git installer can install for one user, and may elevate | Read its source (`install.iss`: `PrivilegesRequired=none`, per-user registry and folder when not an administrator) and the winget manifest (`ElevationRequirement: elevatesSelf`, the same file for both scopes) |
| Windows' ssh-agent needs an administrator to enable | Microsoft's key-management page and GitHub's Windows instructions both say so |
| GitHub's Ed25519 fingerprint | GitHub's fingerprint page, `api.github.com/meta`, and `ssh-keyscan` of `github.com:22` and `ssh.github.com:443` all agree |
| Line endings | `.gitattributes` at `e17cd5b` and at `main` is `* text=auto eol=lf`; CI's last step on Windows checks that `git status` stays empty, and it passes |
| Step 1's last step pushes `owner/P0-O1` | Read in `step1-procedure.md` at `e17cd5b`, step 11 item 4, and `docs/tasks/P0-O1.md`. No such branch is on GitHub yet |
| Where each PC stands | `docs/STATUS.md` sections 1, 7.10, 7.12 to 7.14; `docs/PLAN.md` 3.1, 6.2 step 4; `prompts/02-orchestration-prompt.md` section 1, stop rules 4 to 6 |
| The work PC's commit for step 1 (step 2.14) | 2026-12-02: `docs/STATUS.md` section 3.1, the P0-O1 row, and section 7.15 item 6; `step1-procedure.md` read at `e6b2791` (its step 0, step 11 and the work-PC ending) |
