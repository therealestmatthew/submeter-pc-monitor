"""Static checks of the three fixed rules (AGENTS.md:9-11), run on every push.

Without running Submeter, these tests read the package under `src/submeter` and fail when:

1. a call changes another process (fixed rule 1, observe only);
2. the package asks to elevate (fixed rule 2, no administrator rights);
3. the package imports a network client (fixed rule 3, nothing leaves the machine);
4. `[project] dependencies` names anything but pydantic, psutil and typer;
5. a field of `Settings`, or of any model under it, turns on an action the fixed rules forbid.

Each check is a function that takes a root folder, a `pyproject.toml` or a model class, so every
check runs once on the real package and once on a planted copy under `tmp_path` that it must
catch. A failure here is a fixed-rule finding: it stops the build at once, and the check is
never weakened to make it pass (docs/PLAN.md 6.11 item 5).

What a static check cannot see (docs/PLAN.md 8.9 K48): the checks find calls, names and imports
by their written name. A Win32 call through a name computed at run time on a ctypes library
(`getattr(kernel32, prefix + "Process")`), a module imported by a computed name, and the code of
a dependency itself are not seen here. The run-time checks of P1-W1-T4 (a tagged job's limit
flags read back as 0) and P2-W5-T4 (no socket and no elevated token in every soak) cover part
of that, and reviewers read every ctypes call against the three fixed rules.
"""

from __future__ import annotations

import ast
import re
import tomllib
import typing
from pathlib import Path
from typing import NamedTuple

import pytest
from pydantic import BaseModel

from submeter.core.config import Settings
from submeter.core.models import Record

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "src" / "submeter"
PYPROJECT = ROOT / "pyproject.toml"

# Check 1. psutil methods that read with no argument and change the process with one.
SET_WITH_A_VALUE = frozenset({"nice", "ionice", "cpu_affinity", "rlimit"})
# psutil and os calls that act on a process however they are called (`os.kill` included).
ALWAYS_ACT = frozenset({"suspend", "resume", "kill", "terminate", "send_signal"})
# Win32 functions that change a process, refused wherever they are named.
WIN32_ACTIONS = frozenset(
    {
        "SetPriorityClass",
        "SetProcessAffinityMask",
        "SuspendThread",
        "NtSuspendProcess",
        "TerminateProcess",
    }
)
# Named only by the job-object provider, which reads accounting and sets no limit.
JOB_ACTION = "SetInformationJobObject"
JOB_PROVIDER = "providers/windows/job.py"

# Check 2. Whole words, any case, in every file of the package.
ELEVATION = re.compile(r"\b(runas|requireAdministrator)\b", re.IGNORECASE)

# Check 3. Top-level modules that open a network client.
NETWORK = frozenset({"socket", "http", "urllib", "ssl", "ftplib", "smtplib"})

# Check 4.
RUNTIME_DEPENDENCIES = frozenset({"pydantic", "psutil", "typer"})

# Check 5 (CQ-10 default). A field name, split on "_", that holds one of these words.
FORBIDDEN_SETTING_WORDS = frozenset(
    {
        "priority",
        "affinity",
        "suspend",
        "kill",
        "elevate",
        "elevation",
        "admin",
        "upload",
        "webhook",
        "telemetry",
    }
)
MEMORY_CAP_WORDS = frozenset({"cap", "limit"})  # each counts only next to "memory"


class Finding(NamedTuple):
    path: str  # relative to the checked root, with "/" separators
    line: int
    what: str


def _files(root: Path, pattern: str) -> list[Path]:
    return sorted(p for p in root.rglob(pattern) if p.is_file() and "__pycache__" not in p.parts)


def _relative(path: Path, root: Path) -> str:
    return path.relative_to(root).as_posix()


def _called_name(call: ast.Call) -> str | None:
    if isinstance(call.func, ast.Name):
        return call.func.id
    if isinstance(call.func, ast.Attribute):
        return call.func.attr
    return None


def _written_name(node: ast.AST) -> str | None:
    """A name as a bare name, an attribute, an imported name or a string constant."""
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return node.attr
    if isinstance(node, ast.alias):
        return node.name.rsplit(".", 1)[-1]
    if isinstance(node, ast.Constant) and isinstance(node.value, str | bytes):
        value = node.value
        return value.decode("ascii", "replace") if isinstance(value, bytes) else value
    return None


def process_changes(root: Path) -> list[Finding]:
    """Check 1: every call in `root` that changes another process, and every Win32 action named."""
    found: list[Finding] = []
    for path in _files(root, "*.py"):
        where = _relative(path, root)
        allowed = {JOB_ACTION} if where == JOB_PROVIDER else set()
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                called = _called_name(node)
                has_value = bool(node.args or node.keywords)
                if called in ALWAYS_ACT or (called in SET_WITH_A_VALUE and has_value):
                    found.append(Finding(where, node.lineno, called))
                continue
            name = _written_name(node)
            if name in WIN32_ACTIONS or (name == JOB_ACTION and name not in allowed):
                line = getattr(node, "lineno", 0)
                found.append(Finding(where, line, name))
    return sorted(found)


def elevation_requests(root: Path) -> list[Finding]:
    """Check 2: `runas` or `requireAdministrator` in any file of `root`, not only `.py` files.

    Compiled copies under `__pycache__` are left out: they hold nothing their source does not.
    """
    found: list[Finding] = []
    for path in _files(root, "*"):
        text = path.read_bytes().decode("utf-8", "replace")
        for number, line in enumerate(text.splitlines(), start=1):
            found.extend(
                Finding(_relative(path, root), number, m.group(0)) for m in ELEVATION.finditer(line)
            )
    return found


def network_imports(root: Path) -> list[Finding]:
    """Check 3: `import x`, `import x.y` and `from x import y` of a network module in `root`."""
    found: list[Finding] = []
    for path in _files(root, "*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                modules = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                modules = [node.module]
            else:
                continue
            found.extend(
                Finding(_relative(path, root), node.lineno, top)
                for top in (module.split(".")[0] for module in modules)
                if top in NETWORK
            )
    return sorted(found)


def runtime_dependencies(pyproject: Path) -> set[str]:
    """Check 4: the names in `[project] dependencies`, without version specifiers or extras."""
    project = tomllib.loads(pyproject.read_text(encoding="utf-8"))["project"]
    names: set[str] = set()
    for spec in project.get("dependencies", []):
        match = re.match(r"\s*([A-Za-z0-9][A-Za-z0-9._-]*)", spec)
        assert match, f"cannot read the dependency {spec!r}"
        names.add(re.sub(r"[-_.]+", "-", match.group(1)).lower())
    return names


def _models_in(annotation: object) -> list[type[BaseModel]]:
    if isinstance(annotation, type) and issubclass(annotation, BaseModel):
        return [annotation]
    return [model for arg in typing.get_args(annotation) for model in _models_in(arg)]


def _turns_on_a_forbidden_action(name: str) -> bool:
    words = set(name.lower().split("_"))
    return bool(words & FORBIDDEN_SETTING_WORDS) or (
        "memory" in words and bool(words & MEMORY_CAP_WORDS)
    )


def forbidden_settings(model: type[BaseModel], prefix: str = "") -> list[str]:
    """Check 5: every field of `model`, or of a model under it, that turns on a forbidden action."""
    found: list[str] = []
    for name, field in model.model_fields.items():
        dotted = f"{prefix}{name}"
        names = [name] + ([field.alias] if field.alias else [])
        if any(_turns_on_a_forbidden_action(n) for n in names):
            found.append(dotted)
        for inner in _models_in(field.annotation):
            if inner is not model:
                found.extend(forbidden_settings(inner, dotted + "."))
    return found


# A planted violation: a real module of the package, copied under tmp_path with one line added.
PLANTED_FROM = "providers/psutil_provider.py"


def plant(tmp_path: Path, line: str, at: str = PLANTED_FROM) -> tuple[Path, Finding]:
    """Copy `PLANTED_FROM` to `at` under a new root, add `line`; return the root and its place."""
    root = tmp_path / "submeter"
    target = root / at
    target.parent.mkdir(parents=True, exist_ok=True)
    original = (SOURCE / PLANTED_FROM).read_text(encoding="utf-8").splitlines()
    target.write_text("\n".join([*original, line]) + "\n", encoding="utf-8")
    return root, Finding(at, len(original) + 1, "")


PROCESS_PLANTS = [
    pytest.param("nice", "psutil.Process(pid).nice(19)", id="nice"),
    pytest.param("ionice", "psutil.Process(pid).ionice(psutil.IOPRIO_CLASS_IDLE)", id="ionice"),
    pytest.param("cpu_affinity", "psutil.Process(pid).cpu_affinity([0])", id="cpu_affinity"),
    pytest.param("rlimit", "proc.rlimit(psutil.RLIMIT_AS, (2**30, 2**30))", id="rlimit"),
    pytest.param("suspend", "psutil.Process(pid).suspend()", id="suspend"),
    pytest.param("resume", "psutil.Process(pid).resume()", id="resume"),
    pytest.param("kill", "os.kill(pid, signal.SIGTERM)", id="kill"),
    pytest.param("terminate", "psutil.Process(pid).terminate()", id="terminate"),
    pytest.param("send_signal", "proc.send_signal(signal.SIGSTOP)", id="send_signal"),
    pytest.param(
        "SetPriorityClass",
        "ctypes.windll.kernel32.SetPriorityClass(h, 0x40)",
        id="SetPriorityClass",
    ),
    pytest.param(
        "SetProcessAffinityMask",
        "kernel32.SetProcessAffinityMask(h, 1)",
        id="SetProcessAffinityMask",
    ),
    pytest.param("SuspendThread", "SuspendThread(thread)", id="SuspendThread"),
    pytest.param(
        "NtSuspendProcess", 'getattr(ntdll, "NtSuspendProcess")(h)', id="NtSuspendProcess"
    ),
    pytest.param(
        "TerminateProcess", 'getattr(kernel32, "TerminateProcess")(h, 1)', id="TerminateProcess"
    ),
    pytest.param(
        "SetInformationJobObject",
        "kernel32.SetInformationJobObject(job, 9, info, size)",
        id="SetInformationJobObject",
    ),
]


def test_src_changes_no_process() -> None:
    assert process_changes(SOURCE) == []


@pytest.mark.parametrize(("name", "line"), PROCESS_PLANTS)
def test_the_process_check_catches_each_planted_call(tmp_path: Path, name: str, line: str) -> None:
    root, place = plant(tmp_path, line)
    assert process_changes(root) == [place._replace(what=name)]


def test_reading_nice_and_affinity_is_allowed(tmp_path: Path) -> None:
    root, _ = plant(tmp_path, "current = (proc.nice(), proc.cpu_affinity())")
    assert process_changes(root) == []


def test_set_information_job_object_is_allowed_in_the_job_provider(tmp_path: Path) -> None:
    line = "kernel32.SetInformationJobObject(job, 9, info, size)"
    root, _ = plant(tmp_path, line, at=JOB_PROVIDER)
    assert process_changes(root) == []


def test_src_never_asks_to_elevate() -> None:
    assert elevation_requests(SOURCE) == []


@pytest.mark.parametrize(
    ("word", "line"),
    [
        pytest.param("RunAs", 'ELEVATE = ["Start-Process", "-Verb", "RunAs"]', id="runas"),
        pytest.param(
            "requireAdministrator",
            "MANIFEST = '<requestedExecutionLevel level=\"requireAdministrator\" />'",
            id="requireAdministrator",
        ),
    ],
)
def test_the_elevation_check_catches_each_planted_word(
    tmp_path: Path, word: str, line: str
) -> None:
    root, place = plant(tmp_path, line)
    assert elevation_requests(root) == [place._replace(what=word)]


def test_src_opens_no_network_client() -> None:
    assert network_imports(SOURCE) == []


@pytest.mark.parametrize(
    ("module", "line"),
    [
        pytest.param("socket", "import socket", id="socket"),
        pytest.param("http", "from http import client", id="http"),
        pytest.param("urllib", "import urllib.request", id="urllib"),
        pytest.param("ssl", "from ssl import create_default_context", id="ssl"),
        pytest.param("ftplib", "import ftplib", id="ftplib"),
        pytest.param("smtplib", "from smtplib import SMTP", id="smtplib"),
    ],
)
def test_the_network_check_catches_each_planted_import(
    tmp_path: Path, module: str, line: str
) -> None:
    root, place = plant(tmp_path, line)
    assert network_imports(root) == [place._replace(what=module)]


def test_runtime_dependencies_are_pydantic_psutil_and_typer(tmp_path: Path) -> None:
    assert runtime_dependencies(PYPROJECT) == RUNTIME_DEPENDENCIES
    planted = tmp_path / "pyproject.toml"
    text = PYPROJECT.read_text(encoding="utf-8")
    planted.write_text(
        text.replace("dependencies = [\n", 'dependencies = [\n    "requests[socks]>=2.0",\n', 1),
        encoding="utf-8",
    )
    assert runtime_dependencies(planted) == RUNTIME_DEPENDENCIES | {"requests"}


def test_no_setting_turns_on_a_forbidden_action() -> None:
    assert forbidden_settings(Settings) == []


class _Outbound(Record):
    webhook_url: str = ""


class _PlantedSettings(Settings):
    outbound: tuple[_Outbound, ...] = ()


def test_the_settings_check_catches_a_planted_field() -> None:
    assert forbidden_settings(_PlantedSettings) == ["outbound.webhook_url"]
