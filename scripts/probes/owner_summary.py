"""The summary screens of P0's owner tasks: one word per item of P0-O1's or P0-O2's summary table.

Run it from the repository root. The folder's last part chooses the screen: `probes` gives
P0-O2's 16 items (docs/tasks/P0-W6a-T2.md, Provides), any other folder P0-O1's 14 items:

    uv run python scripts/probes/owner_summary.py docs/review/ground-windows/step1
    uv run python scripts/probes/owner_summary.py docs/review/ground-windows/probes

P0-O1's screen, after steps 1 to 10 of docs/review/ground-windows/step1-procedure.md: each item
is read from the one file its step wrote and gets exactly one word: `pass` or `fail`; for
interrupt and DPC time (decision B4) `subtract`, `keep` or `ask`; or `unavailable`, with the
reason, when the file cannot say. The first of these rules that applies gives the word
(docs/tasks/P0-W3-T4.md, Provides):

1. The file is missing, cannot be read as UTF-8 or UTF-16, or has no last line `exit=<code>`:
   unavailable.
2. The file holds a failing result line: fail (the suspend check's no-sleep line: unavailable).
3. The file holds every passing result line and the exit code is 0: pass, or the B4 word.
4. The exit code is not 0 and the file holds none of the item's result lines: fail.
5. Anything else: unavailable, with the exit code and what was missing or did not agree.

The first line, `$ <command>`, and the echoed script blocks of steps 4 and 10 are never read as a
result: every result pattern needs a value they cannot hold (digits, True or False, a level name).

P0-O2's screen, after the steps of docs/review/ground-windows/probes-procedure.md, reads the
check run's files under `checks/` (docs/PLAN.md 6.2 step 4) and the probes' files: the integrity
level, the seven checks, the platform check and Defender as P0-O1's screen does; `8-marked` is
`pass` with exit=0, or exit=5 with a pytest summary of deselected tests only; probe 1 in each
shell is `pass` or `fail` from its `B1: ` line; probe 2's trigger is `fired` or `not fired`,
read from its `trigger: ` line only in a run the probe marks as a standard user's and not as
"not evidence"; probe 3 is `scheduled task` or `Run key` from its `B3: ` line. Rule 1 applies first
to every item, and a word the file cannot give is `unavailable` with the reason; probes 2 and 3
never read `fail`.

It reads only the files of the folder it is given and the variables USERNAME and USERDOMAIN. It
writes nothing, starts no process, opens no connection and changes nothing. It prints only fixed
words and reasons, numbers, a level name, file names and the commit, never free text from a
file, and every line it prints goes through replace_names.py's replacement of this machine's
names. Exit code: 0 when every item reads pass or a B4 word (P0-O1), or pass, not fired,
scheduled task or Run key (P0-O2); 1 otherwise; 2 for a usage error.
"""

from __future__ import annotations

import importlib.util
import os
import re
import sys
from collections.abc import Callable, Collection, Mapping, Sequence
from pathlib import Path
from types import ModuleType
from typing import cast

PASS, FAIL, UNAVAILABLE = "pass", "fail", "unavailable"
SUBTRACT = "subtract interrupt and DPC"  # scripts/probes/cpu_time_check.py:37-39
KEEP = "keep the busy sum"
ASK = "ask"
B4_WORDS = {SUBTRACT: "subtract", KEEP: "keep", ASK: "ask"}
GOOD = {PASS, *B4_WORDS.values()}

Result = tuple[str, str]  # the word and its reason ("" for pass and the B4 words)
Body = tuple[list[str], int]  # the lines after the `$ ` line and before `exit=`, and the code

EXIT_LINE = re.compile(r"exit=(-?\d+)")
COMMIT_LINE = re.compile(r"[0-9a-fA-F]{40}")
LEVEL_LINE = re.compile(r"Mandatory Label\\([A-Za-z]+(?: [A-Za-z]+)?) Mandatory Level")
ADMIN_LINE = re.compile(r"administrator or root: (True|False)")
RESULTS_LINE = re.compile(r"(\d+) results, (\d+) failed(?:: .*)?")
COUNT_LINE = re.compile(r"since .+: (\d+) events with id 1121 or 1122, (\d+) naming python\.exe")
APPDATA_LINE = re.compile(r".* under OneDrive: (True|False); on a network share: (True|False)")
ACL_FOLDER = r"submeter-step1-acl-\d{8}-\d{6}"
ACL_PATH_LINE = re.compile(rf"(.*?{ACL_FOLDER}(?:\\[^ \\]+)*) (.*)")

ELEVATED = (
    "the window is elevated or not standard; this run does not count, start again in a "
    "PowerShell started normally"
)
NO_SLEEP = "FAIL  the computer slept 60 s or more"
ALLOWED = ("NT AUTHORITY\\SYSTEM", "BUILTIN\\Administrators", "OWNER RIGHTS")
PLACEHOLDER_USERS = ("<domain>\\<user>", "<host>\\<user>")

COMMIT_FILE = "0-commit.txt"
CLOSING = (
    "The restricted share (P0.5) and the clock step have no pass mark and are not shown.",
    "Tell the lead the word on each line. Nothing from this machine is copied, committed or "
    "pushed.",
)
USAGE = "usage: owner_summary.py <folder>   (the folder must exist)"

# P0-O2's screen (docs/tasks/P0-W6a-T2.md, Provides).
PROBES_FOLDER = "probes"  # the last part of docs/review/ground-windows/probes (CQ-30)
FIRED, NOT_FIRED, TASK, RUN_KEY = "fired", "not fired", "scheduled task", "Run key"
PROBES_GOOD = {PASS, NOT_FIRED, TASK, RUN_KEY}
PROBES_CLOSING = (
    "The start-up time (P0.14) has no pass mark and is not shown.",
    "A fail on probe 1 or a trigger that fired, whose reason says it stops the build, stops it: "
    "tell the lead now.",
    "Tell the lead the word on each line. On the work PC nothing from this machine is copied, "
    "committed or pushed.",
)
# pytest's summary line when every test was deselected (`Save 8-marked`, exit=5).
DESELECTED_LINE = re.compile(
    r"(?:=+ )?\d+ deselected(?:, \d+ warnings?)? in \d+(?:\.\d+)?s(?: \(\d+:\d{2}:\d{2}\))?(?: =+)?"
)
B1_LINE = "B1: "  # scripts/probes/job_object.py:1126
B1_STANDS = "the holder design stands"  # job_object.py:75, STANDS
B1_STOP = "stop and ask"  # job_object.py:76, STOP
B1_OWNER = "B1 goes to the owner"  # job_object.py:77, OWNER
B3_LINE = "B3: "  # scripts/probes/autostart.py:373
B3_WORDS = {"scheduled task": TASK, "HKCU Run key": RUN_KEY}  # autostart.py:225, decision
PROBLEM_LINE = "problem: "  # autostart.py:363
DELETE_FAILED = "problem: the delete FAILED"  # autostart.py:345
STANDARD_USER = "running as: a standard user"  # scripts/probes/bulk_snapshot.py:927
RUNNING_AS = "running as: "  # bulk_snapshot.py:922-927
ADMINISTRATOR = "running as: an administrator"  # bulk_snapshot.py:925
NOT_EVIDENCE = "not evidence"  # bulk_snapshot.py:925, 1027 and 1078-1079
TRIGGER_LINE = "trigger: "  # bulk_snapshot.py:1088, describe_trigger at 493-500
TRIGGER_READINGS = (
    ("trigger: fires: ", "fires"),  # bulk_snapshot.py:495
    ("trigger: does not fire: ", "does not fire"),  # bulk_snapshot.py:497
    ("trigger: not judged: ", "not judged"),  # bulk_snapshot.py:1071 and 1085
)


def _load_replace_names() -> ModuleType:
    """replace_names.py from this script's own folder, so that the two never disagree."""
    path = Path(__file__).resolve().parent / "replace_names.py"
    spec = importlib.util.spec_from_file_location("owner_summary_replace_names", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


replace_names = _load_replace_names()


# --- rule 1: the file --------------------------------------------------------------------------


def body(text: str) -> Body | str:
    """The result lines and the exit code, or the reason the file cannot say (rule 1)."""
    lines = text.splitlines()
    filled = [index for index, line in enumerate(lines) if line.strip()]
    last = EXIT_LINE.fullmatch(lines[filled[-1]].strip()) if filled else None
    if last is None:
        return "no exit= line: the step did not finish"
    start = 1 if lines[0].startswith("$ ") else 0  # the command is never read as a result
    return lines[start : filled[-1]], int(last.group(1))


def failed_early(code: int) -> Result:
    return FAIL, f"the command failed (exit={code}) before printing its result"


def _finished(read: Callable[[list[str], int], Result]) -> Callable[[str], Result]:
    def reader(text: str) -> Result:
        found = body(text)
        if isinstance(found, str):
            return UNAVAILABLE, found
        return read(*found)

    reader.__name__ = read.__name__.lstrip("_")
    reader.__doc__ = read.__doc__
    return reader


def _matches(pattern: re.Pattern[str], lines: Sequence[str]) -> list[re.Match[str]]:
    return [found for line in lines if (found := pattern.fullmatch(line.strip()))]


# --- the items ---------------------------------------------------------------------------------


@_finished
def check(lines: list[str], code: int) -> Result:
    """One of the seven checks, from its exit code alone."""
    return (PASS, "") if code == 0 else (FAIL, f"exit={code}")


@_finished
def integrity_level(lines: list[str], code: int) -> Result:
    """0-integrity.txt: one `Mandatory Label\\Medium Mandatory Level` row."""
    levels = [found.group(1) for line in lines if (found := LEVEL_LINE.search(line))]
    other = [level for level in levels if level != "Medium"]
    if other:
        return FAIL, f"{other[0]} Mandatory Level: {ELEVATED}"
    if levels == ["Medium"] and code == 0:
        return PASS, ""
    if code != 0 and not levels:
        return failed_early(code)
    if not levels:
        return UNAVAILABLE, f"exit={code} but no Mandatory Level row"
    if len(levels) > 1:
        return UNAVAILABLE, f"exit={code} with {len(levels)} Mandatory Level rows, not 1"
    return UNAVAILABLE, f"exit={code} although the level is Medium"


@_finished
def platform_check(lines: list[str], code: int) -> Result:
    """platform-check.txt: `administrator or root: False` and `<N> results, 0 failed`."""
    admin = [found.group(1) for found in _matches(ADMIN_LINE, lines)]
    totals = [(int(found.group(1)), int(found.group(2))) for found in _matches(RESULTS_LINE, lines)]
    if "True" in admin:
        return FAIL, f"administrator or root: True: {ELEVATED}"
    failing = [(total, failed) for total, failed in totals if failed > 0]
    if failing:
        total, failed = failing[0]
        return FAIL, f"{failed} of {total} results failed"
    if admin and totals and code == 0:
        return PASS, ""
    if code != 0 and not totals:
        return failed_early(code)
    if not totals:
        return UNAVAILABLE, f"exit={code} but no '<N> results, <M> failed' line"
    if not admin:
        return UNAVAILABLE, f"exit={code} but no 'administrator or root:' line"
    return UNAVAILABLE, f"exit={code} although every result passed"


@_finished
def defender(lines: list[str], code: int) -> Result:
    """defender-asr.txt: the count line, with 0 events naming python.exe."""
    counts = [(int(found.group(1)), int(found.group(2))) for found in _matches(COUNT_LINE, lines)]
    python = [named for _events, named in counts if named > 0]
    if python:
        return (
            FAIL,
            f"{python[0]} events naming python.exe: this stops the build; tell the lead now",
        )
    if counts and code == 0:
        return PASS, ""
    if code != 0 and not counts:
        return FAIL, (
            f"the Defender log could not be read (exit={code}): tell the lead; the owner rules "
            "how it is read (Q4); the build does not stop"
        )
    if not counts:
        return UNAVAILABLE, f"exit={code} but no count line"
    return UNAVAILABLE, f"exit={code} although the count line names 0 events with python.exe"


@_finished
def interrupt_and_dpc(lines: list[str], code: int) -> Result:
    """cpu-time-check.txt: the last `decision: ` line gives subtract, keep or ask. Never fail."""
    decisions = [
        line[len("decision: ") :].strip() for line in lines if line.startswith("decision: ")
    ]
    if not decisions:
        return UNAVAILABLE, f"exit={code} and no decision: line"
    word = B4_WORDS.get(decisions[-1])
    if word is None:
        return UNAVAILABLE, f"exit={code} and the decision: line holds none of the three decisions"
    if code != 0:
        return UNAVAILABLE, f"exit={code} although the decision: line reads {word}"
    return word, ""


@_finished
def suspend_check(lines: list[str], code: int) -> Result:
    """suspend-check.txt: five `PASS  ` lines and no `FAIL  ` line."""
    passed = sum(1 for line in lines if line.startswith("PASS  "))
    failed = sum(1 for line in lines if line.startswith("FAIL  "))
    if any(line.rstrip() == NO_SLEEP for line in lines):
        return UNAVAILABLE, "no sleep of 60 s or more was seen: run step 8's last line again"
    if failed:
        return FAIL, f"{failed} of {passed + failed} checks failed"
    if passed == 5 and code == 0:
        return PASS, ""
    if code != 0 and not passed:
        return failed_early(code)
    if code == 0:
        return UNAVAILABLE, f"exit=0 but {passed} PASS lines, not 5"
    return UNAVAILABLE, f"exit={code} although every result line passed"


def acl_principals(lines: Sequence[str]) -> list[str]:
    """The principal of every entry icacls printed for the acl folder and the folders under it.

    A folder's first line is its path, one space, then the first entry; the path ends at the
    first space after the acl folder's name and the parts after it. A continuation line starts
    with spaces. Blank lines are skipped; a line with no `:(` is not an entry; a line that starts
    without a space and does not hold the acl folder's name ends the acl folder's entries.
    """
    found: list[str] = []
    inside = False
    for line in lines:
        if not line.strip():
            continue
        if not line[0].isspace():
            path_line = ACL_PATH_LINE.fullmatch(line.rstrip())
            inside = path_line is not None
            entry = path_line.group(2) if path_line else ""
        else:
            entry = line.strip()
        if inside and ":(" in entry:
            found.append(entry.split(":(", 1)[0].strip())
    return found


def private_folders(text: str, users: Collection[str]) -> Result:
    """icacls.txt: only SYSTEM, Administrators, OWNER RIGHTS and the user under the acl folder."""
    found = body(text)
    if isinstance(found, str):
        return UNAVAILABLE, found
    lines, code = found
    allowed = {name.casefold() for name in (*ALLOWED, *users)}
    principals = acl_principals(lines)
    others = [name for name in principals if name.casefold() not in allowed]
    if others:
        return FAIL, (
            f"{len(others)} entries name someone other than you, SYSTEM, Administrators or "
            "OWNER RIGHTS; read icacls.txt"
        )
    if principals and code == 0:
        return PASS, ""
    if code != 0 and not principals:
        return failed_early(code)
    if not principals:
        return UNAVAILABLE, "exit=0 but no entry under the acl folder"
    return UNAVAILABLE, f"exit={code} although every entry names an allowed account"


@_finished
def appdata_location(lines: list[str], code: int) -> Result:
    """appdata-location.txt: two `under OneDrive:` lines, every value False."""
    values = [(found.group(1), found.group(2)) for found in _matches(APPDATA_LINE, lines)]
    where = [
        place
        for place, index in (("under OneDrive", 0), ("on a network share", 1))
        if any(pair[index] == "True" for pair in values)
    ]
    if where:
        return FAIL, f"a Submeter folder is {' and '.join(where)}"
    if len(values) == 2 and code == 0:
        return PASS, ""
    if code != 0 and not values:
        return failed_early(code)
    if code == 0:
        return UNAVAILABLE, f"exit=0 but {len(values)} 'under OneDrive:' lines, not 2"
    return UNAVAILABLE, f"exit={code} although both folders are local"


# --- the items of P0-O2 ------------------------------------------------------------------------


def _last(prefix: str, lines: Sequence[str]) -> str | None:
    """The rest of the last line that starts with prefix, or None."""
    found = [line[len(prefix) :].strip() for line in lines if line.startswith(prefix)]
    return found[-1] if found else None


@_finished
def marked_tests(lines: list[str], code: int) -> Result:
    """checks/8-marked.txt: exit=0, or exit=5 with a pytest summary of deselected tests only."""
    if code == 0:
        return PASS, ""
    if code != 5:
        return FAIL, f"exit={code}"
    if _matches(DESELECTED_LINE, lines):
        return PASS, ""
    return FAIL, "exit=5 and not only deselected tests"


@_finished
def probe_1(lines: list[str], code: int) -> Result:
    """job-object-<shell>.txt: the last `B1: ` line (CQ-16, CQ-27)."""
    decision = _last(B1_LINE, lines)
    if decision is None:
        return UNAVAILABLE, f"exit={code} and no B1: line: run the probe again in this shell"
    if decision == B1_STOP:
        return FAIL, "B1: stop and ask: step a or b failed; this stops the build; tell the lead now"
    if decision == B1_OWNER:
        return FAIL, "B1 goes to the owner: step d or h was not as expected; tell the lead"
    if decision != B1_STANDS:
        return UNAVAILABLE, f"exit={code} and the B1: line holds none of the three decisions"
    if code != 0:
        return UNAVAILABLE, f"exit={code} although the B1: line reads {B1_STANDS}"
    return PASS, ""


def not_evidence(lines: Sequence[str]) -> str | None:
    """Why probe 2's run is not evidence, or None when it is a standard user's real run."""
    running = {line.strip() for line in lines if line.startswith(RUNNING_AS)}
    if any(line.startswith(ADMINISTRATOR) for line in running):
        return "an administrator ran it"
    if running != {STANDARD_USER}:
        return "the account could not be checked"
    if any(NOT_EVIDENCE in line.casefold() for line in lines):
        return "a smoke run"
    return None


@_finished
def probe_2(lines: list[str], code: int) -> Result:
    """bulk-snapshot.txt: the last `trigger: ` line, in a run that is evidence (CQ-28)."""
    line = _last(TRIGGER_LINE, lines)
    found = None if line is None else TRIGGER_LINE + line
    reading = next(
        (word for prefix, word in TRIGGER_READINGS if found and found.startswith(prefix)), None
    )
    why = not_evidence(lines)
    if why is not None:
        told = "; tell the lead now" if reading == "fires" else ""
        return UNAVAILABLE, (
            f"this run is not evidence ({why}); the trigger line reads {reading or 'nothing'}{told}"
        )
    if reading == "fires":
        return FIRED, "the trigger fired: this stops the build; tell the lead now"
    if reading == "not judged":
        return UNAVAILABLE, "the trigger was not judged: run the probe again"
    if line is None:
        return UNAVAILABLE, f"exit={code} and no trigger: line"
    if reading is None:
        return UNAVAILABLE, f"exit={code} and the trigger: line holds none of the three readings"
    if code != 0:
        return UNAVAILABLE, f"exit={code} although the trigger line reads does not fire"
    return NOT_FIRED, ""


@_finished
def probe_3(lines: list[str], code: int) -> Result:
    """autostart.txt: the last `B3: ` line, with exit=0 (CQ-29). Never fail."""
    word = B3_WORDS.get(_last(B3_LINE, lines) or "")
    if word is None:
        return UNAVAILABLE, f"exit={code} and no B3: line"
    if code == 0:
        return word, ""
    problems = sum(1 for line in lines if line.startswith(PROBLEM_LINE))
    why = (
        f"exit={code} with {problems} problem lines although B3 reads {word}; read autostart.txt "
        "on this machine"
    )
    if any(line.startswith(DELETE_FAILED) for line in lines):
        why += (
            "; the probe's task was not deleted: remove \\SubmeterAutostartProbe in Task Scheduler"
        )
    return UNAVAILABLE, why


# --- the screen --------------------------------------------------------------------------------

Reader = Callable[[str], Result]
CHECK_FILES = (
    "1-sync",
    "2-ruff-check",
    "3-ruff-format",
    "4-mypy",
    "5-mypy-win32",
    "6-mypy-linux",
    "7-pytest",
)
ITEMS: tuple[tuple[str, str, Reader | None], ...] = (
    ("integrity level", "0-integrity.txt", integrity_level),
    *((f"check {name}", f"{name}.txt", check) for name in CHECK_FILES),
    ("platform check", "platform-check.txt", platform_check),
    ("Defender", "defender-asr.txt", defender),
    ("interrupt and DPC time (B4)", "cpu-time-check.txt", interrupt_and_dpc),
    ("suspend check", "suspend-check.txt", suspend_check),
    ("private folders", "icacls.txt", None),  # needs the names of the current user
    ("AppData and Local AppData", "appdata-location.txt", appdata_location),
)
FILES = (COMMIT_FILE, *(name for _label, name, _reader in ITEMS))

# P0-O2's items, in the order of its summary table; checks/ is `Save`'s folder (docs/PLAN.md 6.2
# step 4), named with a forward slash on both systems.
CHECKS_FOLDER = "checks"
SHELLS = ("terminal", "vscode", "claude-code")
PROBES_ITEMS: tuple[tuple[str, str, Reader | None], ...] = (
    ("integrity level", f"{CHECKS_FOLDER}/0-integrity.txt", integrity_level),
    *((f"check {name}", f"{CHECKS_FOLDER}/{name}.txt", check) for name in CHECK_FILES),
    ("check 8-marked", f"{CHECKS_FOLDER}/8-marked.txt", marked_tests),
    *((f"probe 1 in {shell}", f"job-object-{shell}.txt", probe_1) for shell in SHELLS),
    ("probe 2 trigger (B2)", "bulk-snapshot.txt", probe_2),
    ("probe 3 autostart (B3)", "autostart.txt", probe_3),
    ("platform check", "platform-check.txt", platform_check),
    ("Defender", "defender-asr.txt", defender),
)
PROBES_FILES = (
    f"{CHECKS_FOLDER}/{COMMIT_FILE}",
    *(name for _label, name, _reader in PROBES_ITEMS),
)


def read_text(path: Path) -> str | Result:
    """The decoded text of a file, or `unavailable` with the reason (rule 1)."""
    try:
        data = path.read_bytes()
    except FileNotFoundError:
        return UNAVAILABLE, "missing"
    except OSError:
        return UNAVAILABLE, "cannot be opened"
    decoded = cast(tuple[str, bytes, str] | None, replace_names.decode(data))
    if decoded is None:
        return UNAVAILABLE, "cannot be read as UTF-8 or UTF-16"
    return decoded[0]


def current_users(env: Mapping[str, str]) -> list[str]:
    """The names icacls may print for the current user, before and after replace_names.py."""
    found = list(PLACEHOLDER_USERS)
    user, domain = env.get("USERNAME", ""), env.get("USERDOMAIN", "")
    if user and domain:
        found.insert(0, f"{domain}\\{user}")
    return found


def commit(folder: Path) -> str:
    """The first 12 digits of the commit in 0-commit.txt, or why it is unavailable."""
    text = read_text(folder / COMMIT_FILE)
    if not isinstance(text, str):
        return f"commit unavailable: {text[1]}"
    lines = text.splitlines()
    start = 1 if lines and lines[0].startswith("$ ") else 0
    for line in lines[start:]:
        if COMMIT_LINE.fullmatch(line.strip()):
            return f"commit {line.strip()[:12].lower()}"
    return "commit unavailable: no line of 40 hexadecimal digits"


def summarise(
    folder: Path,
    users: Collection[str],
    items: Sequence[tuple[str, str, Reader | None]] = ITEMS,
) -> list[tuple[str, str, str, str]]:
    """(word, label, file, reason) for each item, in the order of the owner task's summary
    table: P0-O1's by default, or P0-O2's with PROBES_ITEMS."""
    rows = []
    for label, name, reader in items:
        text = read_text(folder.joinpath(*name.split("/")))
        if not isinstance(text, str):
            word, reason = text
        elif reader is None:
            word, reason = private_folders(text, users)
        else:
            word, reason = reader(text)
        rows.append((word, label, name, reason))
    return rows


def render(
    shown: str,
    head: str,
    rows: Sequence[tuple[str, str, str, str]],
    title: str = "Step 1 summary",
    closing: Sequence[str] = CLOSING,
) -> list[str]:
    widths = [max(len(row[column]) for row in rows) for column in range(3)]
    lines = [f"{title} of {shown}, {head}", ""]
    for word, label, name, reason in rows:
        columns = [word.ljust(widths[0]), label.ljust(widths[1]), name.ljust(widths[2])]
        lines.append("  ".join([*columns, reason]).rstrip())
    return [*lines, "", *closing]


def main(argv: Sequence[str]) -> int:
    machine = cast(dict[str, list[str]], replace_names.this_machine())
    patterns = replace_names.plan(**machine)

    def show(line: str) -> None:
        print(cast(tuple[str, int], replace_names.substitute(line, patterns))[0])

    if len(argv) != 1 or not Path(argv[0]).is_dir():
        show(USAGE)
        return 2
    folder = Path(argv[0])
    users = current_users(os.environ)
    if folder.resolve().name == PROBES_FOLDER:  # P0-O2's folder (CQ-30)
        rows = summarise(folder, users, PROBES_ITEMS)
        head = commit(folder / CHECKS_FOLDER)
        lines = render(argv[0], head, rows, "P0-O2 summary", PROBES_CLOSING)
        good = PROBES_GOOD
    else:
        rows = summarise(folder, users)
        lines, good = render(argv[0], commit(folder), rows), GOOD
    for line in lines:
        show(line)
    return 0 if all(row[0] in good for row in rows) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
