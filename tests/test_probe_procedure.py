"""The procedure P0-O2 follows (P0-W6a-T3): docs/review/ground-windows/probes-procedure.md.

These tests read the procedure as UTF-8 text, and docs/PLAN.md for the `Save` block of 6.2 step 4,
and nothing else. They import nothing from scripts/probes/owner_summary.py: the file names and the
summary command are constants copied from docs/tasks/P0-W6a-T2.md (Uses and Provides), the card
that fixes them for the summary screen. `fenced_blocks` and `heading` are written again here, in
the form of tests/test_probe_owner_summary.py, which belongs to P0-W6a-T2 in this wave.
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROCEDURE = ROOT / "docs" / "review" / "ground-windows" / "probes-procedure.md"
PLAN = ROOT / "docs" / "PLAN.md"

# Copied from docs/tasks/P0-W6a-T2.md, Provides: the command line that shows the screen.
SUMMARY_COMMAND = "uv run python scripts/probes/owner_summary.py docs/review/ground-windows/probes"
FOLDER = "docs/review/ground-windows/probes"
GUARD = f"if (git ls-files {FOLDER}) {{"

# Copied from docs/tasks/P0-W6a-T2.md, Uses: the files the summary screen reads, under probes/.
CHECK_FILES = (
    "0-commit.txt",
    "0-integrity.txt",
    "1-sync.txt",
    "2-ruff-check.txt",
    "3-ruff-format.txt",
    "4-mypy.txt",
    "5-mypy-win32.txt",
    "6-mypy-linux.txt",
    "7-pytest.txt",
    "8-marked.txt",
)
SCREEN_FILES = (
    "job-object-terminal.txt",
    "job-object-vscode.txt",
    "job-object-claude-code.txt",
    "bulk-snapshot.txt",
    "autostart.txt",
    "platform-check.txt",
    "defender-asr.txt",
)
# docs/tasks/P0-O2.md, Provides; and this procedure's own start time (docs/tasks/P0-W6a-T3.md).
OWN_FILES = ("startup-time.txt", "probes-start.txt")

CLAUDE_LINE = "uv run python scripts/probes/job_object.py claude-code"
ENDING = "### The work-PC ending"


def procedure_lines() -> list[str]:
    return PROCEDURE.read_text(encoding="utf-8").splitlines()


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


def exact(lines: list[str], text: str) -> int:
    found = [index for index, line in enumerate(lines) if line.strip() == text]
    assert len(found) == 1, f"{text}: {found}"
    return found[0]


def block_lines(lines: list[str], kind: str) -> list[int]:
    """The index of every line inside a fenced block whose info string is `kind`."""
    return [
        index
        for start, end, info in fenced_blocks(lines)
        if info == kind
        for index in range(start + 1, end)
    ]


def written(line: str) -> str | None:
    """The name under $d a PowerShell line writes through Out-File, or None."""
    found = re.search(r'Out-File -Encoding utf8 "\$d\\([^"]+)"', line)
    return found.group(1) if found else None


def plan_saves() -> list[tuple[str, str]]:
    """(name, command) of each `Save` line in docs/PLAN.md 6.2 step 4's first block."""
    lines = PLAN.read_text(encoding="utf-8").splitlines()
    step4 = next(i for i, line in enumerate(lines) if line.startswith("**Step 4. The owner check"))
    start, end, _ = next(block for block in fenced_blocks(lines) if block[0] > step4)
    saves: list[tuple[str, str]] = []
    for line in lines[start + 1 : end]:
        found = re.fullmatch(r"Save (\S+)\s+\{ (.*) \}", line.strip())
        if found:
            saves.append((found.group(1), found.group(2)))
    return saves


def test_the_procedure_saves_each_file_the_screen_reads() -> None:
    lines = procedure_lines()
    powershell = block_lines(lines, "powershell")
    expected = {f"checks\\{name}" for name in CHECK_FILES} | set(SCREEN_FILES) | set(OWN_FILES)
    names = {written(lines[index]) for index in powershell} - {None}
    for name in sorted(expected):
        assert name in names, name
    assert names == expected, names - expected
    bash = [lines[index] for index in block_lines(lines, "bash")]
    assert any(f"{FOLDER}/job-object-claude-code.txt" in line for line in bash)
    # Nothing outside a fenced block writes a file either.
    inside = set(powershell) | set(block_lines(lines, "bash"))
    for index, line in enumerate(lines):
        if index not in inside:
            assert written(line) is None, line


def test_the_check_run_uses_the_plans_commands() -> None:
    lines = procedure_lines()
    step1, step2 = heading(lines, 1), heading(lines, 2)
    saves = plan_saves()
    assert [name for name, _ in saves] == [name.removesuffix(".txt") for name in CHECK_FILES]
    in_step1 = lines[step1:step2]
    for name, command in saves:
        matching = [
            line
            for line in in_step1
            if f"Run {{ {command} }}" in line and f'"$d\\checks\\{name}.txt"' in line
        ]
        assert len(matching) == 1, (name, command)
    fenced = "\n".join(lines[index] for index in block_lines(lines, "powershell"))
    for shell in ("terminal", "vscode"):
        assert (
            f"Run {{ uv run python scripts/probes/job_object.py {shell} }}"
            f' | Out-File -Encoding utf8 "$d\\job-object-{shell}.txt"'
        ) in fenced
    assert CLAUDE_LINE in fenced
    assert CLAUDE_LINE in "\n".join(lines[index] for index in block_lines(lines, "bash"))
    for script, name in (
        ("scripts/probes/bulk_snapshot.py", "bulk-snapshot.txt"),
        ("scripts/probes/autostart.py", "autostart.txt"),
        ("scripts/platform_check.py", "platform-check.txt"),
    ):
        assert f'Run {{ uv run python {script} }} | Out-File -Encoding utf8 "$d\\{name}"' in fenced


def opening_of(lines: list[str], closing: int) -> int:
    """The line where the braces closed on line `closing` were opened."""
    depth = 0
    for index in range(closing, -1, -1):
        depth += lines[index].count("}") - lines[index].count("{")
        if depth <= 0:
            return index
    raise AssertionError(f"no opening brace for line {closing}")


def test_every_file_starts_with_its_command_and_ends_with_exit() -> None:
    lines = procedure_lines()
    blocks = fenced_blocks(lines)
    run = [
        (start, end)
        for start, end, _ in blocks
        if any("function Run(" in line for line in lines[start:end])
    ]
    assert len(run) == 1
    body = [line.strip() for line in lines[run[0][0] : run[0][1]]]
    assert '"`$ $text"' in body
    assert '"exit=$code"' in body
    assert body.index('"`$ $text"') < body.index('"exit=$code"')

    claude = 0
    for index in block_lines(lines, "powershell"):
        line = lines[index]
        if written(line) is None:
            continue
        stripped = line.strip()
        if "job-object-claude-code.txt" in line:
            # The Claude Code one-liner writes its own `$ ` line and `exit=` line, without Run.
            claude += 1
            assert f"'$ {CLAUDE_LINE}'" in line
            assert "exit=$LASTEXITCODE" in line
            assert line.index(f"'$ {CLAUDE_LINE}'") < line.index("exit=$LASTEXITCODE")
        elif stripped.startswith("}"):
            assert lines[opening_of(lines, index)].strip().startswith("Run {"), line
        else:
            assert stripped.startswith("Run {"), line
    assert claude == 1

    bash = [lines[index].strip() for index in block_lines(lines, "bash")]
    assert len(bash) == 1
    line = bash[0]
    assert line.startswith(f"{{ echo '$ {CLAUDE_LINE}'; ")
    assert f'echo "exit=$?"; }} > {FOLDER}/job-object-claude-code.txt 2>&1' in line
    in_bash = set(block_lines(lines, "bash"))
    for index, text in enumerate(lines):
        if index not in in_bash:
            assert not re.search(r'[^-]> *"?docs', text), text


def test_both_machines_end_on_the_summary_screen() -> None:
    lines = procedure_lines()
    step8, step9 = heading(lines, 8), heading(lines, 9)
    ending = exact(lines, ENDING)
    assert step8 < ending < step9
    holding = [index for index, line in enumerate(lines) if SUMMARY_COMMAND in line]
    assert holding
    for index in holding:
        assert "Run {" not in lines[index] and "Out-File" not in lines[index], lines[index]
    powershell = set(block_lines(lines, "powershell"))
    assert any(step8 < index < ending and index in powershell for index in holding)
    step8_text = "\n".join(lines[step8:ending])
    assert "stops the build" in step8_text
    assert "tell the lead now" in step8_text


def test_the_work_pc_path_commits_nothing() -> None:
    lines = procedure_lines()
    step0, step1, step6, step9 = (heading(lines, number) for number in (0, 1, 6, 9))
    ending = exact(lines, ENDING)
    blocks = fenced_blocks(lines)

    def block_of(index: int) -> tuple[int, int, str] | None:
        return next((block for block in blocks if block[0] < index < block[1]), None)

    assert "personal pc only" in lines[step9].lower()
    assert "personal pc only" in lines[step6].lower()
    commits = [
        index
        for index, line in enumerate(lines)
        if re.search(r"git (add|commit|push|switch -c)", line)
    ]
    assert commits and all(index > step9 for index in commits)

    restores = [
        index for index, line in enumerate(lines) if re.search(r"git (restore|clean)", line)
    ]
    assert any("git restore" in lines[index] for index in restores)
    assert any("git clean" in lines[index] for index in restores)
    for index in restores:
        line = lines[index]
        assert ending < index < step9, line
        assert block_of(index) is not None, line
        assert FOLDER in line, line
        assert set(re.findall(r"docs[\\/][\w\\/.-]*", line)) == {FOLDER}, line
        if "git restore" in line:
            assert line.lstrip().startswith(GUARD), line

    assert any("restore lines" in line for line in lines[step0:step1])
    ending_text = "\n".join(lines[ending:step9])
    for phrase in ("no branch", "no commit", "no push"):
        assert phrase in ending_text, phrase


def test_the_personal_pc_replaces_names_and_checks_before_the_commit() -> None:
    lines = procedure_lines()
    step9 = heading(lines, 9)
    end = next(
        (index for index in range(step9 + 1, len(lines)) if lines[index].startswith("## ")),
        len(lines),
    )
    order = (
        "git switch -c owner/P0-O2",
        f"scripts/probes/replace_names.py {FOLDER}",
        f"git add {FOLDER}",
        f"git grep --cached -n -i -F -e $env:USERNAME -e $env:COMPUTERNAME -- {FOLDER}",
        "git commit",
        "git push origin owner/P0-O2",
    )
    fenced = set(block_lines(lines, "powershell"))
    at = step9
    for text in order:
        found = next(
            (index for index in range(at + 1, end) if index in fenced and text in lines[index]),
            None,
        )
        assert found is not None, f"{text} after line {at + 1}"
        at = found


def test_nothing_runs_elevated_and_a_block_stops_the_run() -> None:
    lines = procedure_lines()
    step0, step1, step2, step3, step9 = (heading(lines, n) for n in (0, 1, 2, 3, 9))
    ending = exact(lines, ENDING)
    opening = lines[:step0]
    assert any(
        "Run as administrator" in line and re.search(r"\b(not|never)\b", line) for line in opening
    )
    step2_text = "\n".join(lines[step2:step3])
    assert "VS Code" in step2_text and "Claude Code" in step2_text
    assert "started normally" in step2_text
    assert "administrator" in step2_text.lower()
    before = "\n".join(lines[:step1])
    ending_text = "\n".join(lines[ending:step9])
    for phrase in ("request to elevate", "security software"):
        assert phrase in before, phrase
        assert phrase in ending_text, phrase
    for start, end, _ in fenced_blocks(lines):
        for line in lines[start:end]:
            assert not re.search(r"runas|-verb|sudo|start-process", line, re.IGNORECASE), line
