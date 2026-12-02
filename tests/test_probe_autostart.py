"""Probe 3, per-user autostart (P0-W5-T2, R50, gate P0.10, decision B3).

The script is loaded by path, because scripts/ is not a package. It registers a logon task with
the 8 settings of docs/17-build-prompt.md:260 only on Windows, in main(); what these tests call
runs on both systems: the task XML it generates from scripts/probes/autostart_task.xml, the
comparison of that XML with what `schtasks /Query /XML` reads back, and the decision for B3.

The read-back XML is inline, in the Task Scheduler schema Microsoft documents
(http://schemas.microsoft.com/windows/2004/02/mit/task, docs/PLAN.md 7.3.1 "A Task Scheduler
read-back XML", documentation-shaped): the elements and the order `schtasks /Query /XML` prints
them in, with a made-up user, host and SID that are no one's (AGENTS.md, fixtures anonymised).
"""

from __future__ import annotations

import functools
import importlib.util
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from types import ModuleType

PROBES = Path(__file__).resolve().parents[1] / "scripts" / "probes"
NS = {"t": "http://schemas.microsoft.com/windows/2004/02/mit/task"}

USER = r"EXAMPLE-PC\exampleuser"  # made up: DOMAIN\user as USERDOMAIN and USERNAME give it
SID = "S-1-5-21-1111111111-2222222222-3333333333-1001"  # made up, in the documented SID form
COMMAND = r"C:\Example\.venv\Scripts\pythonw.exe"
ARGUMENTS = r'-I -c "print(1)" "C:\Example\Temp\marker.txt"'


@functools.cache
def probe() -> ModuleType:
    spec = importlib.util.spec_from_file_location("probe_autostart", PROBES / "autostart.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module  # dataclasses look their module up here
    spec.loader.exec_module(module)
    return module


def generated() -> str:
    text = probe().task_xml(user=USER, command=COMMAND, arguments=ARGUMENTS)
    assert isinstance(text, str)
    return text


# What `schtasks /Query /TN \SubmeterAutostartProbe /XML` prints for the task registered from
# the generated XML, in the documented schema: Task Scheduler adds RegistrationInfo's Date,
# Author and URI, keeps the trigger's user as written, gives the principal's user as a SID and
# writes out the settings with their values. Every one of the 8 settings matches.
READ_BACK = f"""\
<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo>
    <Date>2026-12-02T10:15:00</Date>
    <Author>{USER}</Author>
    <Description>Submeter autostart probe (P0-W5-T2), deleted when it ends</Description>
    <URI>\\SubmeterAutostartProbe</URI>
  </RegistrationInfo>
  <Triggers>
    <LogonTrigger>
      <Enabled>true</Enabled>
      <UserId>{USER}</UserId>
    </LogonTrigger>
  </Triggers>
  <Principals>
    <Principal id="Author">
      <UserId>{SID}</UserId>
      <LogonType>InteractiveToken</LogonType>
      <RunLevel>LeastPrivilege</RunLevel>
    </Principal>
  </Principals>
  <Settings>
    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>
    <DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>
    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <AllowHardTerminate>true</AllowHardTerminate>
    <StartWhenAvailable>false</StartWhenAvailable>
    <RunOnlyIfNetworkAvailable>false</RunOnlyIfNetworkAvailable>
    <IdleSettings>
      <StopOnIdleEnd>false</StopOnIdleEnd>
      <RestartOnIdle>false</RestartOnIdle>
    </IdleSettings>
    <AllowStartOnDemand>true</AllowStartOnDemand>
    <Enabled>true</Enabled>
    <Hidden>false</Hidden>
    <RunOnlyIfIdle>false</RunOnlyIfIdle>
    <WakeToRun>false</WakeToRun>
    <ExecutionTimeLimit>PT0S</ExecutionTimeLimit>
    <Priority>5</Priority>
    <RestartOnFailure>
      <Interval>PT1M</Interval>
      <Count>3</Count>
    </RestartOnFailure>
  </Settings>
  <Actions Context="Author">
    <Exec>
      <Command>{COMMAND}</Command>
      <Arguments>-I -c "print(1)" "C:\\Example\\Temp\\marker.txt"</Arguments>
    </Exec>
  </Actions>
</Task>
"""


def test_the_task_xml_carries_the_eight_settings() -> None:
    task = ET.fromstring(generated())
    assert task.tag == "{http://schemas.microsoft.com/windows/2004/02/mit/task}Task"

    def text(path: str) -> str | None:
        found = task.find(path, NS)
        assert found is not None, f"{path} is missing"
        return found.text

    # 1. an InteractiveToken logon trigger for the current user
    assert text("t:Triggers/t:LogonTrigger/t:UserId") == USER
    assert text("t:Principals/t:Principal/t:UserId") == USER
    assert text("t:Principals/t:Principal/t:LogonType") == "InteractiveToken"
    # 2. and 3. starts and keeps running on battery
    assert text("t:Settings/t:DisallowStartIfOnBatteries") == "false"
    assert text("t:Settings/t:StopIfGoingOnBatteries") == "false"
    # 4. no time limit
    assert text("t:Settings/t:ExecutionTimeLimit") == "PT0S"
    # 5. a second start while one runs is ignored
    assert text("t:Settings/t:MultipleInstancesPolicy") == "IgnoreNew"
    # 6. restart on failure
    assert task.find("t:Settings/t:RestartOnFailure", NS) is not None
    assert text("t:Settings/t:RestartOnFailure/t:Interval")
    assert int(text("t:Settings/t:RestartOnFailure/t:Count") or "0") >= 1
    # 7. normal priority, not the default 7
    assert text("t:Settings/t:Priority") == "5"
    # 8. never elevated
    assert text("t:Principals/t:Principal/t:RunLevel") == "LeastPrivilege"
    # and the action the probe runs once
    assert text("t:Actions/t:Exec/t:Command") == COMMAND
    assert text("t:Actions/t:Exec/t:Arguments") == ARGUMENTS


def test_a_matching_read_back_passes_eight_of_eight() -> None:
    found = probe().compare(generated(), READ_BACK, same_user=[SID])
    assert (found.matched, found.total) == (8, 8)
    assert found.differing == []
    assert len(found.rows) == 8


def test_a_read_back_that_differs_names_the_setting() -> None:
    changed = READ_BACK.replace(
        "<DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>",
        "<DisallowStartIfOnBatteries>true</DisallowStartIfOnBatteries>",
    )
    assert changed != READ_BACK
    found = probe().compare(generated(), changed, same_user=[SID])
    assert (found.matched, found.total) == (7, 8)
    assert found.differing == ["DisallowStartIfOnBatteries"]


def test_a_trigger_user_read_back_as_the_sid_matches_and_hides_the_sid() -> None:
    # Review round 1: the SID the comparison accepts is printed in its line, and the owner
    # commits that output; replace_names.py does not replace SIDs, so the line shows <user-sid>.
    as_sid = READ_BACK.replace(f"<UserId>{USER}</UserId>", f"<UserId>{SID}</UserId>")
    assert as_sid.count(SID) == 2  # the trigger's user and the principal's
    found = probe().compare(generated(), as_sid, same_user=[SID])
    assert (found.matched, found.total) == (8, 8)
    lines = [row.line() for row in found.rows]
    assert not [line for line in lines if SID in line]
    assert "read back user <user-sid>, LogonType InteractiveToken: match" in lines[0]


def test_a_refused_registration_decides_the_run_key() -> None:
    assert probe().decision(1) == "HKCU Run key"
    assert probe().decision(-2147024891) == "HKCU Run key"  # E_ACCESSDENIED, as a signed int


def test_an_accepted_registration_decides_the_scheduled_task() -> None:
    assert probe().decision(0) == "scheduled task"
