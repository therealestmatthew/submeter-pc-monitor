"""The step-1 summary screen of P0 (P0-W3-T4): scripts/probes/owner_summary.py and the steps of
docs/review/ground-windows/step1-procedure.md that run it.

The script is loaded by path, because scripts/ is not a package. Every input here is inline and
made up for the test in the shape the procedure writes (docs/PLAN.md 7.3): `$ <command>` first
(for steps 4 and 10 the whole echoed script block, copied from the procedure), the output, then
`exit=<code>` last, with CRLF line endings, written as bytes. None was read from a real machine,
and every name in them is planted and made up (`zelda`, `bluefin-lab`, `ACMECORP`).
"""

from __future__ import annotations

import functools
import importlib.util
import os
import re
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from types import ModuleType

import pytest

from submeter.store.files import FileMap

ROOT = Path(__file__).resolve().parents[1]
PROBES = ROOT / "scripts" / "probes"
PROCEDURE = ROOT / "docs" / "review" / "ground-windows" / "step1-procedure.md"
SUMMARY_COMMAND = "uv run python scripts/probes/owner_summary.py docs/review/ground-windows/step1"
GUARD = "if (git ls-files docs/review/ground-windows/step1) {"


@functools.cache
def load(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(
        f"owner_summary_test_{name}", PROBES / f"{name}.py"
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module  # dataclasses look their module up here
    spec.loader.exec_module(module)
    return module


# Planted names, made up for these tests. None is the name of a real user, host or domain.
PLANTED: dict[str, list[str]] = {
    "users": ["zelda"],
    "hosts": ["bluefin-lab.corp.example", "bluefin-lab"],
    "domains": ["ACMECORP"],
    "homes": ["C:\\Users\\zelda"],
}

# The 14 labels of the screen: the left column of docs/tasks/P0-O1.md's summary table.
LABELS = [
    "integrity level",
    "check 1-sync",
    "check 2-ruff-check",
    "check 3-ruff-format",
    "check 4-mypy",
    "check 5-mypy-win32",
    "check 6-mypy-linux",
    "check 7-pytest",
    "platform check",
    "Defender",
    "interrupt and DPC time (B4)",
    "suspend check",
    "private folders",
    "AppData and Local AppData",
]
B4 = "interrupt and DPC time (B4)"
COMMIT = "0123456789abcdef0123456789abcdef01234567"  # made up: 40 hexadecimal digits

# --- the files of a clean run ------------------------------------------------------------------

# Step 1, procedure line 61: the commit and the status of the folder being written.
COMMIT_FILE = [
    "$ git rev-parse HEAD; git status --short",
    COMMIT,
    "?? docs/review/ground-windows/step1/",
    "exit=0",
]

# Step 1, procedure line 62: Select-String prints the matching `whoami /groups` row between
# blank lines.
INTEGRITY_ECHO = '$ whoami /groups | Select-String "Mandatory Level"'
INTEGRITY_ROW = (
    "Mandatory Label\\{} Mandatory Level Label            S-1-16-8192"
    "                                                   "
)


def integrity_file(level: str | None, code: int = 0) -> list[str]:
    rows = [] if level is None else ["", INTEGRITY_ROW.format(level), ""]
    return [INTEGRITY_ECHO, *rows, f"exit={code}"]


# Step 2, procedure lines 72-78: the seven checks, each run through `Run`.
CHECKS = {
    "1-sync.txt": ("uv sync --locked", "Resolved 27 packages in 3ms"),
    "2-ruff-check.txt": ("uv run ruff check", "All checks passed!"),
    "3-ruff-format.txt": ("uv run ruff format --check", "61 files already formatted"),
    "4-mypy.txt": ("uv run mypy src tests", "Success: no issues found in 61 source files"),
    "5-mypy-win32.txt": (
        "uv run mypy --platform win32 src tests",
        "Success: no issues found in 61 source files",
    ),
    "6-mypy-linux.txt": (
        "uv run mypy --platform linux src tests",
        "Success: no issues found in 61 source files",
    ),
    "7-pytest.txt": (
        'uv run pytest -m "not owner_machine and not session and not hardware and not soak" -rsxX',
        "============ 180 passed, 3 skipped in 41.20s ============",
    ),
}


def check_file(name: str, code: int = 0) -> list[str]:
    command, output = CHECKS[name]
    return [f"$ {command}", output, f"exit={code}"]


# Step 3, procedure line 90: scripts/platform_check.py prints `administrator or root: ` (:186),
# one `<verdict> <name>: <detail>` line per result (:39) and `<N> results, <M> failed` (:195).
def platform_file(
    admin: str = "False", summary: str = "12 results, 0 failed", code: int = 0
) -> list[str]:
    return [
        "$ uv run python scripts/platform_check.py",
        "Windows-11-10.0.26100-SP0 | Python 3.13.5 | psutil 7.2.2",
        f"administrator or root: {admin}",
        "",
        "PASS  check_lock: a second holder was refused",
        "PASS  check_provider: 212 processes read, 14 restricted",
        "",
        summary,
        f"exit={code}",
    ]


# Step 4, procedure lines 100-111: `Run` echoes the whole script block, trimmed, after `$ `.
DEFENDER_ECHO = [
    "$ try {",
    "    $events = @(Get-WinEvent -ErrorAction Stop -FilterHashtable @{",
    '      LogName = "Microsoft-Windows-Windows Defender/Operational"; Id = 1121, 1122; '
    "StartTime = $start })",
    "  } catch {",
    '    if ($_.FullyQualifiedErrorId -notlike "NoMatchingEventsFound*") { throw }',
    "    $events = @()",
    "  }",
    '  $python = @($events | Where-Object { $_.Message -match "pythonw?\\.exe" })',
    '  "since $($start.ToString("o")): $($events.Count) events with id 1121 or 1122, '
    '$($python.Count) naming python.exe"',
    "  $python | Format-List TimeCreated, Id, Message",
]


def defender_count(events: int, python: int) -> str:
    # Procedure line 109, with the time of step 3 made up.
    return (
        f"since 2026-11-28T10:15:00.1234567+01:00: {events} events with id 1121 or 1122, "
        f"{python} naming python.exe"
    )


def defender_file(*output: str, code: int = 0) -> list[str]:
    return [*DEFENDER_ECHO, *output, f"exit={code}"]


# Step 5, procedure line 121: scripts/probes/cpu_time_check.py's lines 112, 121, 122, 128,
# 130 and 131, for two cores.
def cpu_file(decision: str, code: int = 0) -> list[str]:
    cores = [
        f"repetition {number} core {index:>3}: r1=1.0002 r2=1.0251"
        for number in (1, 2, 3)
        for index in (0, 1)
    ]
    return [
        "$ uv run python scripts/probes/cpu_time_check.py",
        "Windows-11-10.0.26100-SP0 | Python 3.13.5 | psutil 7.2.2",
        "2 logical cores, 3 repetitions of 10 s",
        "r1 = d(user + system + idle) / elapsed; r2 = d(user + system + idle + interrupt + dpc)",
        *cores,
        f"decision: {decision}",
        "reason: r1 within 1.00 +- 0.01 on every core in every repetition",
        f"exit={code}",
    ]


# Step 8, procedure lines 202-234: the suspend check's lines, then its five PASS or FAIL lines.
SUSPEND_NAMES = [
    "the computer slept 60 s or more",
    "the batch is a gap",
    "interval_s includes the time asleep",
    "the clock that counts suspend moved by the whole time",
    "the clock that stops in suspend moved by the time awake only",
]


def suspend_file(failed: tuple[str, ...] = (), code: int | None = None) -> list[str]:
    results = [f"{'FAIL' if name in failed else 'PASS'}  {name}" for name in SUSPEND_NAMES]
    exit_code = (1 if failed else 0) if code is None else code
    return [
        '$ uv run python "$tools\\suspend_check.py"',
        "first snapshot taken; waiting up to 600 s for a sleep of 60 s or more",
        "largest jump of the wall clock (the time asleep, to about 1 s): 131.0 s",
        "wall clock moved 151.2 s",
        "clock that counts suspend (QueryPerformanceCounter) moved 151.2 s",
        "clock that stops in suspend (QueryUnbiasedInterruptTime) moved 20.3 s",
        "sampler: gap=True interval_s=151.2",
        *results,
        f"exit={exit_code}",
    ]


# Step 9, procedure line 258: `icacls $env:TEMP; icacls $acl /T`. icacls prints a folder's
# path, one space and its first entry, then the other entries on lines indented to line up,
# then a blank line; /T does that for each folder under the first, and each call ends with a
# `Successfully processed` line. The home folder holds a space, as a real one may.
TEMP = "C:\\Users\\Zelda Q\\AppData\\Local\\Temp"
ACL = TEMP + "\\submeter-step1-acl-20261128-101500"
SYSTEM, ADMINS, OWNER = "NT AUTHORITY\\SYSTEM", "BUILTIN\\Administrators", "OWNER RIGHTS"
YOU = "ACMECORP\\zelda"
FOLDERS = ["settings", "data", "data\\raw", "state", "state\\logs"]  # FileMap.ensure()'s folders


def icacls_block(path: str, principals: list[str], rights: str = "(OI)(CI)(F)") -> list[str]:
    pad = " " * (len(path) + 1)
    first, *rest = principals
    return [f"{path} {first}:{rights}", *(f"{pad}{name}:{rights}" for name in rest), ""]


TEMP_BLOCK = [
    *icacls_block(TEMP, [YOU, SYSTEM, ADMINS, "BUILTIN\\Users"]),
    "Successfully processed 1 files; Failed processing 0 files",
]


def acl_lines(
    you: str = YOU, extra: dict[str, str] | None = None, first: dict[str, str] | None = None
) -> list[str]:
    """The acl folder's entries: the root, then each folder FileMap.ensure() makes.

    extra adds one entry at the end of the named folder's entries; first replaces the principal
    on the named folder's first line.
    """
    lines = icacls_block(ACL, [SYSTEM, ADMINS, you], "(I)(OI)(CI)(F)")
    for folder in FOLDERS:
        names = [(first or {}).get(folder, SYSTEM), ADMINS, OWNER]
        if folder in (extra or {}):
            names.append((extra or {})[folder])
        lines += icacls_block(f"{ACL}\\{folder}", names)
    return [*lines, "Successfully processed 6 files; Failed processing 0 files"]


def icacls_file(acl: list[str] | None = None, code: int = 0) -> list[str]:
    body = acl_lines() if acl is None else acl
    return ["$ icacls $env:TEMP; icacls $acl /T", *TEMP_BLOCK, *body, f"exit={code}"]


# Step 10, procedure lines 266-285: the echoed script block, then the values and the two
# `under OneDrive:` lines of line 279.
APPDATA_ECHO = [
    '$ $key = "HKCU:\\Software\\Microsoft\\Windows\\CurrentVersion\\Explorer\\User Shell Folders"',
    '  Get-ItemProperty -Path $key -Name "AppData", "Local AppData" -ErrorAction Stop | '
    'Format-List "AppData", "Local AppData"',
    "  $item = Get-Item -Path $key",
    '  foreach ($value in "AppData", "Local AppData") {',
    "    \"$value as stored: $($item.GetValue($value, $null, 'DoNotExpandEnvironmentNames'))\"",
    "  }",
    '  "APPDATA=$env:APPDATA"',
    '  "LOCALAPPDATA=$env:LOCALAPPDATA"',
    "  $clouds = @($env:OneDrive, $env:OneDriveCommercial, $env:OneDriveConsumer | "
    "Where-Object { $_ } | Select-Object -Unique)",
    "  \"OneDrive folders: $(if ($clouds) { $clouds -join '; ' } else { 'none set' })\"",
    '  foreach ($folder in (Join-Path $env:APPDATA "Submeter"), (Join-Path $env:LOCALAPPDATA '
    '"Submeter")) {',
    '    $under = @($clouds | Where-Object { $folder.StartsWith($_.TrimEnd("\\") + "\\", '
    "[StringComparison]::OrdinalIgnoreCase) })",
    '    "$folder under OneDrive: $($under.Count -gt 0); on a network share: '
    "$($folder.StartsWith('\\\\'))\"",
    "  }",
    "  foreach ($parent in $env:APPDATA, $env:LOCALAPPDATA) {",
    "    $info = Get-Item -Force -Path $parent",
    '    "$parent attributes: $($info.Attributes); link type: $(if ($info.LinkType) { '
    "$info.LinkType } else { 'none' })\"",
    "  }",
]
ROAMING = "C:\\Users\\Zelda Q\\AppData\\Roaming"
LOCAL = "C:\\Users\\Zelda Q\\AppData\\Local"


def appdata_result(folder: str, onedrive: str = "False", share: str = "False") -> str:
    return f"{folder}\\Submeter under OneDrive: {onedrive}; on a network share: {share}"


APPDATA_VALUES = [
    "",
    f"AppData       : {ROAMING}",
    f"Local AppData : {LOCAL}",
    "",
    "AppData as stored: %USERPROFILE%\\AppData\\Roaming",
    "Local AppData as stored: %USERPROFILE%\\AppData\\Local",
    f"APPDATA={ROAMING}",
    f"LOCALAPPDATA={LOCAL}",
    "OneDrive folders: C:\\Users\\Zelda Q\\OneDrive - ACMECORP",
]
APPDATA_PARENTS = [
    f"{ROAMING} attributes: Directory; link type: none",
    f"{LOCAL} attributes: Directory; link type: none",
]


def appdata_file(
    results: list[str] | None = None, after: list[str] | None = None, code: int = 0
) -> list[str]:
    found = [appdata_result(ROAMING), appdata_result(LOCAL)] if results is None else results
    tail = APPDATA_PARENTS if after is None else after
    return [*APPDATA_ECHO, *APPDATA_VALUES, *found, *tail, f"exit={code}"]


def clean_files() -> dict[str, list[str]]:
    files = {
        "0-commit.txt": COMMIT_FILE,
        "0-integrity.txt": integrity_file("Medium"),
        **{name: check_file(name) for name in CHECKS},
        "platform-check.txt": platform_file(),
        "defender-asr.txt": defender_file(defender_count(3, 0)),
        "cpu-time-check.txt": cpu_file("subtract interrupt and DPC"),
        "suspend-check.txt": suspend_file(),
        "icacls.txt": icacls_file(),
        "appdata-location.txt": appdata_file(),
    }
    return files


def text(lines: list[str], newline: str = "\r\n") -> str:
    return newline.join(lines) + newline


def write_folder(
    folder: Path,
    files: dict[str, list[str]],
    encode: Callable[[str], bytes] = lambda value: value.encode("utf-8-sig"),
    newline: str = "\r\n",
) -> Path:
    """Write each file as Out-File -Encoding utf8 does in Windows PowerShell 5.1 by default."""
    folder.mkdir(parents=True, exist_ok=True)
    for name, lines in files.items():
        (folder / name).write_bytes(encode(text(lines, newline)))
    return folder


@pytest.fixture
def summary(monkeypatch: pytest.MonkeyPatch) -> ModuleType:
    """The script, with this machine's names replaced by the planted ones."""
    module = load("owner_summary")
    monkeypatch.setenv("USERNAME", "zelda")
    monkeypatch.setenv("USERDOMAIN", "ACMECORP")
    monkeypatch.setattr(module.replace_names, "this_machine", lambda: dict(PLANTED))
    return module


def screen(
    summary: ModuleType, folder: Path, capsys: pytest.CaptureFixture[str]
) -> tuple[int, dict[str, list[str]], str]:
    """main's exit code, each label's columns (word, label, file, reason), and the whole output."""
    code: int = summary.main([str(folder)])
    out = capsys.readouterr().out
    rows: dict[str, list[str]] = {}
    for line in out.splitlines():
        parts = re.split(r" {2,}", line.strip())
        if len(parts) >= 3 and parts[1] in LABELS:
            assert parts[1] not in rows, f"two lines for {parts[1]}"
            rows[parts[1]] = parts
    return code, rows, out


def words(rows: dict[str, list[str]]) -> dict[str, str]:
    return {label: parts[0] for label, parts in rows.items()}


def reason(rows: dict[str, list[str]], label: str) -> str:
    parts = rows[label]
    return parts[3] if len(parts) > 3 else ""


# --- the screen --------------------------------------------------------------------------------


def test_a_clean_folder_reads_pass_on_every_item(
    summary: ModuleType, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    folder = write_folder(tmp_path / "step1", clean_files())
    code, rows, out = screen(summary, folder, capsys)
    assert list(rows) == LABELS
    assert words(rows) == {label: "subtract" if label == B4 else "pass" for label in LABELS}
    assert all(reason(rows, label) == "" for label in LABELS)
    assert rows["Defender"][2] == "defender-asr.txt"
    assert COMMIT[:12] in out and COMMIT[:13] not in out  # CQ-22: the first 12 digits
    assert "no pass mark" in out
    assert "Tell the lead the word on each line." in out
    assert "Nothing from this machine is copied, committed or pushed." in out
    assert code == 0


def test_each_check_reads_its_exit_line(summary: ModuleType) -> None:
    for name in CHECKS:
        assert summary.check(text(check_file(name))) == ("pass", "")
        word, why = summary.check(text(check_file(name, code=1)))
        assert word == "fail" and "exit=1" in why
        broken = check_file(name)[:-1]  # the step did not finish: no exit= line last
        word, why = summary.check(text(broken))
        assert word == "unavailable" and "no exit= line" in why


def test_integrity_level(summary: ModuleType) -> None:
    assert summary.integrity_level(text(integrity_file("Medium"))) == ("pass", "")
    word, why = summary.integrity_level(text(integrity_file("High")))
    assert word == "fail"
    assert "High Mandatory Level" in why and "does not count" in why
    # The echoed command alone holds "Mandatory Level" but no level row.
    word, why = summary.integrity_level(text([INTEGRITY_ECHO, "", "exit=0"]))
    assert word == "unavailable" and "exit=0" in why
    two = [INTEGRITY_ECHO, INTEGRITY_ROW.format("Medium"), INTEGRITY_ROW.format("Medium"), "exit=0"]
    assert summary.integrity_level(text(two))[0] == "unavailable"


def test_platform_check(summary: ModuleType) -> None:
    assert summary.platform_check(text(platform_file())) == ("pass", "")
    word, why = summary.platform_check(
        text(platform_file(summary="12 results, 2 failed: x, y", code=1))
    )
    assert word == "fail" and "2 of 12" in why
    word, why = summary.platform_check(text(platform_file(admin="True")))
    assert word == "fail" and "does not count" in why
    traceback = [
        "$ uv run python scripts/platform_check.py",
        "Traceback (most recent call last):",
        '  File "scripts/platform_check.py", line 24, in <module>',
        "ModuleNotFoundError: No module named 'psutil'",
        "exit=1",
    ]
    word, why = summary.platform_check(text(traceback))
    assert word == "fail" and "exit=1" in why
    neither = ["$ uv run python scripts/platform_check.py", "something else", "exit=0"]
    assert summary.platform_check(text(neither))[0] == "unavailable"


def test_defender(summary: ModuleType) -> None:
    assert summary.defender(text(defender_file(defender_count(3, 0)))) == ("pass", "")
    word, why = summary.defender(text(defender_file(defender_count(3, 1))))
    assert word == "fail" and "stops the build" in why
    # A standard user who cannot read the log (procedure line 97): the error, then exit=1.
    denied = defender_file("Get-WinEvent : Attempted to perform an unauthorized operation.", code=1)
    word, why = summary.defender(text(denied))
    assert word == "fail"
    assert "could not be read" in why and "Q4" in why
    assert "stops the build" not in why  # CQ-14, answered with its default on 2026-11-28
    word, _why = summary.defender(text(defender_file(defender_count(3, 0), code=1)))
    assert word == "unavailable"  # rule 5
    # The echo's `$($python.Count) naming python.exe` is not a count.
    word, _why = summary.defender(text(defender_file()))
    assert word == "unavailable"


def test_interrupt_and_dpc_decision(summary: ModuleType) -> None:
    check = load("cpu_time_check")
    assert (summary.SUBTRACT, summary.KEEP, summary.ASK) == (check.SUBTRACT, check.KEEP, check.ASK)
    assert summary.interrupt_and_dpc(text(cpu_file(check.SUBTRACT))) == ("subtract", "")
    assert summary.interrupt_and_dpc(text(cpu_file(check.KEEP))) == ("keep", "")
    assert summary.interrupt_and_dpc(text(cpu_file(check.ASK))) == ("ask", "")
    # cpu_time_check.py:117-120 where it cannot measure.
    linux = [
        "$ uv run python scripts/probes/cpu_time_check.py",
        "Linux-6.8.0-x86_64-with-glibc2.39 | Python 3.13.5 | psutil 7.2.2",
        "unavailable: cpu_times on this system has no interrupt or dpc field, so neither ratio "
        "can be measured. Run this on Windows.",
        "exit=2",
    ]
    word, why = summary.interrupt_and_dpc(text(linux))
    assert word == "unavailable" and "exit=2" in why
    assert summary.interrupt_and_dpc(text(cpu_file("something new")))[0] == "unavailable"
    assert summary.interrupt_and_dpc(text(cpu_file(check.SUBTRACT, code=1)))[0] == "unavailable"


def test_suspend_check(summary: ModuleType) -> None:
    assert summary.suspend_check(text(suspend_file())) == ("pass", "")
    word, why = summary.suspend_check(text(suspend_file(failed=("the batch is a gap",))))
    assert word == "fail" and "1" in why
    word, why = summary.suspend_check(
        text(suspend_file(failed=("the computer slept 60 s or more", "the batch is a gap")))
    )
    assert word == "unavailable" and "run step 8" in why  # CQ-20


def test_private_folders(summary: ModuleType) -> None:
    users = summary.current_users({"USERNAME": "zelda", "USERDOMAIN": "ACMECORP"})
    assert YOU in users
    assert summary.private_folders(text(icacls_file()), users) == ("pass", "")
    # After replace_names.py has run, the user reads <domain>\<user>.
    replaced = icacls_file(acl_lines(you="<domain>\\<user>"))
    assert summary.private_folders(text(replaced), users) == ("pass", "")
    # Someone else on the last folder, after the blank lines of the folders before it.
    other = icacls_file(acl_lines(extra={"state\\logs": "ACMECORP\\someone"}))
    word, why = summary.private_folders(text(other), users)
    # The card's fixed reason says "someone other than you", so the check is on the principal.
    assert word == "fail" and "1 entries" in why and "acmecorp\\someone" not in why.lower()
    users_first = icacls_file(acl_lines(first={"data": "BUILTIN\\Users"}))
    word, why = summary.private_folders(text(users_first), users)
    assert word == "fail" and "1 entries" in why and "users" not in why.lower()
    # Only the $env:TEMP block: no entry under the acl folder.
    word, _why = summary.private_folders(text(icacls_file([])), users)
    assert word == "unavailable"
    word, why = summary.private_folders(text(icacls_file([], code=1)), users)
    assert word == "fail" and "exit=1" in why  # rule 4
    word, _why = summary.private_folders(text(icacls_file(code=1)), users)
    assert word == "unavailable"  # rule 5


def test_appdata_location(summary: ModuleType) -> None:
    assert summary.appdata_location(text(appdata_file())) == ("pass", "")
    onedrive = appdata_file([appdata_result(ROAMING, onedrive="True"), appdata_result(LOCAL)])
    word, why = summary.appdata_location(text(onedrive))
    assert word == "fail" and "under OneDrive" in why
    assert "Roaming" not in why and "zelda" not in why.lower()
    # The echoed block's own line 279 holds no True or False.
    one = appdata_file([appdata_result(LOCAL)], after=[])
    assert summary.appdata_location(text(one))[0] == "unavailable"
    # Procedure lines 281-284 failed after line 279 printed.
    late = appdata_file(after=["Get-Item : Access to the path is denied."], code=1)
    assert summary.appdata_location(text(late))[0] == "unavailable"


def test_a_missing_or_unreadable_file_is_unavailable(
    summary: ModuleType, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    folder = write_folder(tmp_path / "step1", clean_files())
    (folder / "defender-asr.txt").unlink()
    # Latin-1 without a byte-order mark: neither UTF-8 nor UTF-16.
    (folder / "suspend-check.txt").write_bytes(
        "PASS  caf\xe9 d\xe9j\xe0 vu\r\nexit=0\r\n".encode("latin-1")
    )
    (folder / "0-integrity.txt").write_bytes(b"")
    code, rows, _out = screen(summary, folder, capsys)
    assert rows["Defender"][0] == "unavailable" and "missing" in reason(rows, "Defender")
    assert rows["suspend check"][0] == "unavailable"
    assert "cannot be read" in reason(rows, "suspend check")
    assert rows["integrity level"][0] == "unavailable"
    assert code == 1


def test_utf16_and_utf8_files_give_the_same_words(
    summary: ModuleType, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _code, clean, _out = screen(summary, write_folder(tmp_path / "bom", clean_files()), capsys)
    variants: dict[str, tuple[Callable[[str], bytes], str]] = {
        "utf16": (lambda value: b"\xff\xfe" + value.encode("utf-16-le"), "\r\n"),  # a bare >
        "utf8": (lambda value: value.encode("utf-8"), "\r\n"),  # PowerShell 7
        "lf": (lambda value: value.encode("utf-8"), "\n"),
    }
    for name, (encode, newline) in variants.items():
        folder = write_folder(tmp_path / name, clean_files(), encode, newline)
        code, rows, _out = screen(summary, folder, capsys)
        assert words(rows) == words(clean), name
        assert len(rows) == 14 and code == 0


def test_the_screen_never_shows_a_name(
    summary: ModuleType,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    home = tmp_path / "Users" / "zelda"
    planted = {**PLANTED, "homes": [str(home)]}
    monkeypatch.setattr(summary.replace_names, "this_machine", lambda: dict(planted))
    files = clean_files()
    files["icacls.txt"] = icacls_file(acl_lines(extra={"data": "ACMECORP\\someone"}))
    folder = write_folder(home / "submeter" / "docs" / "zelda-step1", files)
    code, rows, out = screen(summary, folder, capsys)
    assert "<home>" in out or "<user>" in out
    assert not any(name in out.lower() for name in ("zelda", "bluefin", "acmecorp"))
    assert rows["private folders"][0] == "fail"
    assert "\\someone" not in reason(rows, "private folders").lower()  # no principal
    assert code == 1


def test_exit_codes(
    summary: ModuleType, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    clean = write_folder(tmp_path / "clean", clean_files())
    assert screen(summary, clean, capsys)[0] == 0
    failing = clean_files()
    failing["2-ruff-check.txt"] = check_file("2-ruff-check.txt", code=1)
    assert screen(summary, write_folder(tmp_path / "failing", failing), capsys)[0] == 1
    missing = write_folder(tmp_path / "missing", clean_files())
    (missing / "appdata-location.txt").unlink()
    assert screen(summary, missing, capsys)[0] == 1
    for argv in ([], [str(tmp_path / "no-such-folder")], [str(clean / "1-sync.txt")]):
        assert summary.main(argv) == 2
        assert "usage" in capsys.readouterr().out


# --- the procedure -----------------------------------------------------------------------------


def test_the_procedure_runs_the_summary_on_the_files_it_writes(summary: ModuleType) -> None:
    procedure = PROCEDURE.read_text(encoding="utf-8")
    assert SUMMARY_COMMAND in procedure
    expected = {
        "0-commit.txt",
        "0-integrity.txt",
        *CHECKS,
        "platform-check.txt",
        "defender-asr.txt",
        "cpu-time-check.txt",
        "suspend-check.txt",
        "icacls.txt",
        "appdata-location.txt",
    }
    assert set(summary.FILES) == expected
    for name in summary.FILES:
        assert f'Out-File -Encoding utf8 "$d\\{name}"' in procedure, name
    platform_source = (ROOT / "scripts" / "platform_check.py").read_text(encoding="utf-8")
    assert "administrator or root: " in platform_source and "results, " in platform_source
    cpu_source = (PROBES / "cpu_time_check.py").read_text(encoding="utf-8")
    assert "decision: " in cpu_source


def fenced_blocks(lines: list[str]) -> list[tuple[int, int, str]]:
    """(opening fence, closing fence, info string) of each fenced block, indented or not."""
    blocks: list[tuple[int, int, str]] = []
    opened: tuple[int, str] | None = None
    for index, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith("```"):
            if opened is None:
                opened = (index, stripped[3:].strip())
            else:
                blocks.append((opened[0], index, opened[1]))
                opened = None
    assert opened is None, "a fenced block is not closed"
    return blocks


def heading(lines: list[str], number: int) -> int:
    found = [index for index, line in enumerate(lines) if line.startswith(f"## {number}. ")]
    assert len(found) == 1, f"step {number}: {found}"
    return found[0]


def test_the_work_pc_path_commits_nothing() -> None:
    lines = PROCEDURE.read_text(encoding="utf-8").splitlines()
    step0, step1, step11, step12 = (heading(lines, number) for number in (0, 1, 11, 12))
    blocks = fenced_blocks(lines)

    def block_of(index: int) -> tuple[int, int, str] | None:
        return next((block for block in blocks if block[0] < index < block[1]), None)

    # Step 0: the work PC's guarded clean-up, in a fenced block of its own before `Run`'s block.
    cleanups = [
        index
        for index, line in enumerate(lines)
        if line.lstrip().startswith(GUARD)
        and "Remove-Item" in line
        and "docs\\review\\ground-windows\\step1" in line
    ]
    assert len(cleanups) == 1
    cleanup = block_of(cleanups[0])
    assert cleanup is not None and cleanup[2] == "powershell"
    assert step0 < cleanup[0] and cleanup[1] < step1
    assert any("work pc" in line.lower() for line in lines[cleanup[0] : cleanup[1]])
    run = [
        block
        for block in blocks
        if any("function Run(" in line for line in lines[block[0] : block[1]])
    ]
    assert len(run) == 1 and cleanup[1] < run[0][0]
    assert any("restore lines" in line for line in lines[step0:step1])  # the restart note

    # The restore lines: only in the work-PC ending, in a fenced block, only on step1/.
    restores = [
        index for index, line in enumerate(lines) if re.search(r"git (restore|clean)", line)
    ]
    assert any("git restore" in lines[index] for index in restores)
    assert any("git clean" in lines[index] for index in restores)
    for index in restores:
        assert step11 < index < step12, lines[index]
        assert block_of(index) is not None, lines[index]
        assert "docs/review/ground-windows/step1" in lines[index]
        if "git restore" in lines[index]:
            assert lines[index].lstrip().startswith(GUARD)

    # Step 11 is the work PC's, step 12 the personal PC's, and only step 12 commits.
    assert "work pc only" in lines[step11].lower()
    assert "personal pc only" in lines[step12].lower()
    commits = [
        index
        for index, line in enumerate(lines)
        if re.search(r"git (add|commit|push|switch -c)", line)
    ]
    assert commits and all(index > step12 for index in commits)
    runs = [index for index, line in enumerate(lines) if SUMMARY_COMMAND in line]
    assert runs and all(step11 < index < step12 for index in runs)
    step11_text = "\n".join(lines[step11:step12])
    assert "python.exe" in step11_text and "Q4" in step11_text


# --- on Windows: a folder FileMap.ensure() made ------------------------------------------------


def console_text(data: bytes) -> str:
    """icacls writes in the console's code page, or UTF-16 on some systems."""
    if b"\x00" in data:
        return data.decode("utf-16-le", errors="replace")
    return data.decode("oem" if sys.platform == "win32" else "utf-8", errors="replace")


@pytest.mark.skipif(
    sys.platform != "win32", reason="icacls and Windows folder lists exist only on Windows"
)
def test_a_folder_made_by_filemap_reads_pass_on_windows(tmp_path: Path) -> None:
    summary = load("owner_summary")
    files = FileMap.discover(
        {"SUBMETER_HOME": str(tmp_path / "submeter-step1-acl-20261128-101500")}
    )
    files.ensure()
    done = subprocess.run(
        ["icacls", str(files.settings_dir), "/T"], capture_output=True, timeout=60, check=False
    )
    output = console_text(done.stdout + done.stderr)
    saved = f"$ icacls {files.settings_dir} /T\r\n{output}\r\nexit={done.returncode}\r\n"
    users = summary.current_users(os.environ)
    assert summary.private_folders(saved, users) == ("pass", ""), saved
