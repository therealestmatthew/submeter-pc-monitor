"""Probe 3: can a standard user register a logon task for Submeter (P0-W5-T2, R50, P0.10, B3).

Run it from the repository root, as the signed-in standard user, never elevated:

    uv run python scripts/probes/autostart.py

On Windows it fills in scripts/probes/autostart_task.xml for the current user, with the 8
settings `submeter daemon install` will use (docs/17-build-prompt.md:260), and then:

1. registers it with `schtasks /Create /XML` as the task \\SubmeterAutostartProbe (a name
   `daemon install` will not use);
2. reads it back with `schtasks /Query /XML` and compares each of the 8 settings, one line each;
3. starts it once with `schtasks /Run`; its action is this environment's Python, in a folder
   the user can write to, writing a marker file in a new folder under the user's temporary
   folder, and the probe waits up to 60 s for the marker;
4. deletes it with `schtasks /Delete`, also when an earlier step failed, and says if the
   delete failed; then removes the marker's folder;
5. records the effective AppLocker policy and the Device Guard status through
   `powershell.exe -NoProfile -Command`, which say whether policy lets a program in a
   user-writable folder run at all;
6. prints the decision row for B3 (docs/15-phases-and-decisions.md:19): "scheduled task" if
   `/Create` exited 0 as the standard user, otherwise "HKCU Run key". A refused registration is
   a result, never retried with more rights.

It ends with a summary, one line per item, for the owner to read off the screen. The output
names the user and the host: run scripts/probes/replace_names.py over the saved file before it
is committed. The user's SID is printed as <user-sid>.

It changes no other process and opens no connection. The task's Priority 5 is the start
priority of the task's own action, set in its own definition. On other systems it says it
needs Windows and exits 2.
"""

from __future__ import annotations

import codecs
import csv
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from string import Template
from xml.sax.saxutils import escape

TEMPLATE = Path(__file__).resolve().with_name("autostart_task.xml")
TASK_NAME = r"\SubmeterAutostartProbe"
NS = "{http://schemas.microsoft.com/windows/2004/02/mit/task}"
DECLARATION = '<?xml version="1.0" encoding="UTF-16"?>\n'
MARKER_WAIT_S = 60.0
SCHTASKS_TIMEOUT_S = 60.0
POWERSHELL_TIMEOUT_S = 120.0
SID_SHOWN = "<user-sid>"

# The value the Task Scheduler schema gives a setting whose element is absent, as Microsoft
# documents it, so that a read-back that leaves out a default is still compared fairly.
SCHEMA_DEFAULTS = {
    "DisallowStartIfOnBatteries": "true",
    "StopIfGoingOnBatteries": "true",
    "ExecutionTimeLimit": "PT72H",
    "MultipleInstancesPolicy": "IgnoreNew",
    "Priority": "7",
    "RunLevel": "LeastPrivilege",
}
LOGON = "LogonTrigger, InteractiveToken, current user"
RESTART = "RestartOnFailure"
# The 8 settings of docs/17-build-prompt.md:260, in its order, and where each is in the task.
SETTINGS = (
    (LOGON, ""),
    ("DisallowStartIfOnBatteries", "Settings/DisallowStartIfOnBatteries"),
    ("StopIfGoingOnBatteries", "Settings/StopIfGoingOnBatteries"),
    ("ExecutionTimeLimit", "Settings/ExecutionTimeLimit"),
    ("MultipleInstancesPolicy", "Settings/MultipleInstancesPolicy"),
    (RESTART, ""),
    ("Priority", "Settings/Priority"),
    ("RunLevel", "Principals/Principal/RunLevel"),
)

APPLOCKER = "Get-AppLockerPolicy -Effective -Xml"
DEVICE_GUARD = (
    r"Get-CimInstance -Namespace root\Microsoft\Windows\DeviceGuard -ClassName Win32_DeviceGuard"
    " | Format-List *"
)
# What the task's action runs: write "ran" to the path given as its one argument.
MARKER_CODE = "import pathlib,sys; pathlib.Path(sys.argv[1]).write_text('ran', encoding='ascii')"


@dataclass(frozen=True)
class Row:
    """One of the 8 settings: the value registered, the value read back, and whether they match."""

    name: str
    expected: str
    found: str
    matches: bool

    def line(self) -> str:
        verdict = "match" if self.matches else "DIFFERS"
        return f"{self.name}: expected {self.expected}; read back {self.found}: {verdict}"


@dataclass(frozen=True)
class Comparison:
    rows: tuple[Row, ...]

    @property
    def matched(self) -> int:
        return sum(row.matches for row in self.rows)

    @property
    def total(self) -> int:
        return len(self.rows)

    @property
    def differing(self) -> list[str]:
        return [row.name for row in self.rows if not row.matches]


@dataclass(frozen=True)
class Ran:
    """A command's exit code (None when it could not be started or timed out) and its output."""

    command: str
    exit: int | None
    output: str


def task_xml(*, user: str, command: str, arguments: str) -> str:
    """The task to register: the template with the user and the action filled in, XML-escaped."""
    template = TEMPLATE.read_text(encoding="utf-8")
    body = template[template.index("<Task ") :]  # without the comment that heads the file
    filled = Template(body).substitute(
        user=escape(user), command=escape(command), arguments=escape(arguments)
    )
    return DECLARATION + filled


def parse_task(text: str) -> ET.Element:
    """The <Task> element of a task XML, as registered or as `schtasks /Query /XML` prints it."""
    root = ET.fromstring(text.lstrip("﻿").strip())
    if root.tag != f"{NS}Task":
        raise ValueError(f"a task XML has <Task> at its root, got <{root.tag}>")
    return root


def _text(task: ET.Element, path: str) -> str | None:
    found = task.find("/".join(f"{NS}{part}" for part in path.split("/")))
    if found is None:
        return None
    return (found.text or "").strip()


def _effective(task: ET.Element, name: str, path: str) -> tuple[str, str]:
    """The setting's value, and how to show it: an absent element shows the schema's default."""
    value = _text(task, path)
    if value is not None:
        return value, value
    default = SCHEMA_DEFAULTS[name]
    return default, f"{default} (element absent: the schema's default)"


def _logon(task: ET.Element) -> tuple[str | None, str | None]:
    """The logon trigger's user and the principal's LogonType; the user is None without one."""
    trigger = task.find(f"{NS}Triggers/{NS}LogonTrigger")
    user = None if trigger is None else _text(trigger, "UserId")
    return user, _text(task, "Principals/Principal/LogonType")


def _restart(task: ET.Element) -> str:
    if task.find(f"{NS}Settings/{NS}RestartOnFailure") is None:
        return "absent (no restart on failure)"
    interval = _text(task, "Settings/RestartOnFailure/Interval")
    count = _text(task, "Settings/RestartOnFailure/Count")
    return f"Interval={interval} Count={count}"


def compare(expected: str, read_back: str, same_user: Iterable[str] = ()) -> Comparison:
    """Each of the 8 settings in the registered XML against the read-back.

    `same_user` holds the current user's SID, which the read-back may give in place of the name
    registered. A user read back as one of them is shown as <user-sid>, never as itself, because
    the owner commits these lines and replace_names.py does not replace SIDs.
    """
    want, got = parse_task(expected), parse_task(read_back)
    aliases = {name.casefold() for name in same_user}
    rows: list[Row] = []
    for name, path in SETTINGS:
        if name == LOGON:
            want_user, want_type = _logon(want)
            got_user, got_type = _logon(got)
            by_alias = got_user is not None and got_user.casefold() in aliases
            same = by_alias or (
                got_user is not None and got_user.casefold() == (want_user or "").casefold()
            )
            matches = same and got_type == want_type
            shown_user = SID_SHOWN if by_alias else got_user
            found = "no logon trigger" if got_user is None and got_type is None else None
            rows.append(
                Row(
                    name,
                    f"user {want_user}, LogonType {want_type}",
                    found or f"user {shown_user}, LogonType {got_type}",
                    matches,
                )
            )
        elif name == RESTART:
            wanted, had = _restart(want), _restart(got)
            rows.append(Row(name, wanted, had, wanted == had))
        else:
            wanted = _effective(want, name, path)[0]
            value, shown = _effective(got, name, path)
            rows.append(Row(name, wanted, shown, value.casefold() == wanted.casefold()))
    return Comparison(tuple(rows))


def decision(create_exit: int | None) -> str:
    """B3 (docs/15-phases-and-decisions.md:19): the scheduled task if /Create exited 0."""
    return "scheduled task" if create_exit == 0 else "HKCU Run key"


def decode(raw: bytes) -> str:
    """A console program's output: UTF-16 or UTF-8 where it says so, else the OEM code page."""
    if raw.startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE)):
        return raw.decode("utf-16")
    if len(raw) >= 2 and raw[1] == 0:  # UTF-16 LE without a byte-order mark
        return raw.decode("utf-16-le", "replace")
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raw.decode("oem" if sys.platform == "win32" else "latin-1", "replace")


def _run(args: Sequence[str], timeout_s: float) -> Ran:
    shown = subprocess.list2cmdline(args)
    try:
        done = subprocess.run(args, capture_output=True, timeout=timeout_s, check=False)
    except (OSError, subprocess.TimeoutExpired) as failed:
        return Ran(shown, None, f"{type(failed).__name__}: {failed}")
    output = decode(done.stdout) + decode(done.stderr)
    return Ran(shown, done.returncode, output.strip())


def _show(title: str, ran: Ran, hide: str | None = None) -> None:
    exit_shown = "not run to the end" if ran.exit is None else str(ran.exit)
    print(f"{title}: exit {exit_shown}")
    print(f"  command: {ran.command}")
    output = ran.output if not hide else ran.output.replace(hide, SID_SHOWN)
    for line in output.splitlines() or ["(no output)"]:
        print(f"  | {line}")
    print(flush=True)


def _current_sid() -> str | None:
    """The current user's SID, from `whoami /user /fo csv /nh`: "domain\\user","S-1-5-..."."""
    ran = _run(["whoami", "/user", "/fo", "csv", "/nh"], SCHTASKS_TIMEOUT_S)
    if ran.exit != 0:
        return None
    for fields in csv.reader(ran.output.splitlines()):
        if fields and fields[-1].upper().startswith("S-1-"):
            return fields[-1]
    return None


def _action_python() -> Path:
    """This environment's pythonw.exe, which opens no console window, else its python.exe."""
    here = Path(sys.executable)
    windowless = here.with_name("pythonw.exe")
    return windowless if windowless.is_file() else here


def _wait_for(marker: Path, limit_s: float) -> float | None:
    """Seconds until the marker holds "ran", or None if it does not within the limit."""
    started = time.monotonic()
    while time.monotonic() - started < limit_s:
        try:
            if marker.read_text(encoding="ascii") == "ran":
                return time.monotonic() - started
        except OSError:
            pass
        time.sleep(0.5)
    return None


def main() -> int:
    print("Probe 3, per-user autostart (P0-W5-T2, gate P0.10, decision B3)")
    print(f"when: {datetime.now(UTC).isoformat(timespec='seconds')}")
    print(f"system: {platform.platform()} | Python {platform.python_version()}")
    if sys.platform != "win32":
        print("unavailable: Task Scheduler exists only on Windows. Run this on Windows.")
        return 2
    domain, name = os.environ.get("USERDOMAIN", ""), os.environ.get("USERNAME", "")
    user = f"{domain}\\{name}" if domain else name
    sid = _current_sid()
    folder = Path(tempfile.mkdtemp(prefix="submeter-autostart-probe-"))
    marker = folder / "marker.txt"
    action = _action_python()
    arguments = subprocess.list2cmdline(["-I", "-c", MARKER_CODE, str(marker)])
    registered = task_xml(user=user, command=str(action), arguments=arguments)
    definition = folder / "task.xml"
    definition.write_text(registered, encoding="utf-16")  # with a byte-order mark
    print(f"task: {TASK_NAME}")
    print(f"user: {user}")
    print(f"action: {action} {arguments}")
    print(f"marker folder (removed at the end): {folder}")
    print(flush=True)

    create = query = run = delete = None
    comparison: Comparison | None = None
    waited: float | None = None
    problems: list[str] = []
    try:
        create = _run(
            ["schtasks", "/Create", "/TN", TASK_NAME, "/XML", str(definition), "/F"],
            SCHTASKS_TIMEOUT_S,
        )
        _show("schtasks /Create /XML", create)
        if create.exit == 0:
            query = _run(["schtasks", "/Query", "/TN", TASK_NAME, "/XML"], SCHTASKS_TIMEOUT_S)
            _show("schtasks /Query /XML (the read-back XML)", query, hide=sid)
            if query.exit == 0:
                try:
                    comparison = compare(registered, query.output, [sid] if sid else [])
                except (ET.ParseError, ValueError) as failed:
                    problems.append(f"read-back not compared: {type(failed).__name__}: {failed}")
            run = _run(["schtasks", "/Run", "/TN", TASK_NAME], SCHTASKS_TIMEOUT_S)
            _show("schtasks /Run", run)
            if run.exit == 0:
                waited = _wait_for(marker, MARKER_WAIT_S)
    except Exception as failed:  # a probe reports what broke, and still deletes the task
        problems.append(f"stopped early: {type(failed).__name__}: {failed}")
    finally:
        if create is not None and create.exit not in (None, 0):
            print("schtasks /Delete: not run, because /Create refused the task\n")
        else:  # registered, or perhaps registered: /Create timed out or a step broke
            delete = _run(["schtasks", "/Delete", "/TN", TASK_NAME, "/F"], SCHTASKS_TIMEOUT_S)
            _show("schtasks /Delete", delete)
            if delete.exit != 0:
                problems.append(f"the delete FAILED: remove {TASK_NAME} in Task Scheduler")
        shutil.rmtree(folder, ignore_errors=True)
        if folder.exists():
            problems.append(f"the marker folder was not removed: {folder}")

    print("comparison of the 8 settings")
    if comparison is None:
        print("  not made: the task was not registered and read back")
    else:
        for row in comparison.rows:
            print(f"  {row.line()}")
        print(f"  settings matching: {comparison.matched} of {comparison.total}")
    print(flush=True)

    _show("AppLocker, effective policy", _run(_powershell(APPLOCKER), POWERSHELL_TIMEOUT_S))
    _show("Device Guard status", _run(_powershell(DEVICE_GUARD), POWERSHELL_TIMEOUT_S))

    for problem in problems:
        print(f"problem: {problem}")
    print("summary (P0.10)")
    print(f"  /Create exit: {_exit(create)}")
    print(f"  /Query exit: {_exit(query)}")
    matched = "not compared" if comparison is None else f"{comparison.matched} of 8"
    print(f"  settings matching: {matched}")
    print(f"  /Run exit: {_exit(run)}")
    wrote = "not run" if run is None else "no" if waited is None else f"yes, {waited:.1f} s"
    print(f"  /Run wrote its marker file: {wrote}")
    print(f"  /Delete exit: {_exit(delete)}")
    print(f"B3: {decision(None if create is None else create.exit)}")
    return 1 if problems else 0


def _powershell(command: str) -> list[str]:
    return ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", command]


def _exit(ran: Ran | None) -> str:
    if ran is None:
        return "not run"
    return "not run to the end" if ran.exit is None else str(ran.exit)


if __name__ == "__main__":
    sys.exit(main())
