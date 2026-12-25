"""Classify how each Windows boot since a given time came about.

Answers the owner's question after any restart: did the machine come back by
itself (a programmatic restart), or did someone have to press the power button?

Tier 0 (deterministic code). The decision table is `classify_end()`; every row
has a test in scripts/test_boot_classify.py, and the last row escalates.

Sources (Windows System log, read-only):
  Kernel-General 12  the OS started (one per boot)
  Kernel-Boot 20     LastShutdownGood for the run before this boot
  Kernel-Power 109   the kernel began a shutdown transition (ShutdownActionType)
  Kernel-Power 41    the previous run ended without a clean shutdown
  User32 1074        a process asked for a restart or power-off
POWER_ACTION values (winnt.h): 4 Shutdown, 5 ShutdownReset (restart), 6 ShutdownOff.

Usage:
  python scripts/boot_classify.py --since 2026-12-25T16:50:00Z
  python scripts/boot_classify.py --since ... --json
  python scripts/boot_classify.py --events fixture.json --since ...   (offline)
Exit: 0 every boot came back by itself; 2 at least one needed the power button
or crashed; 3 a run could not be classified (a person has to look).
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

RESTART_ACTION = 5
POWER_OFF_ACTIONS = {4, 6}
SOON_AFTER_RESTART = timedelta(minutes=10)

# Verdict codes. "came_back_by_itself" is what the owner asked to tell apart.
VERDICTS = {
    "RESTART_CLEAN": (True, "Programmatic restart: Windows shut down cleanly and came back by itself."),
    "SHUTDOWN_CLEAN": (False, "Clean power-off was requested; someone powered the machine on (expected)."),
    "POWER_LOST": (False, "The machine went off without a clean shutdown, with no crash and no button press "
                          "recorded; someone had to power it on."),
    "FORCED_OFF": (False, "The machine hung and the power button was used to force it off."),
    "BUGCHECK": (True, "Windows crashed (bugcheck) and restarted."),
    "UNKNOWN": (None, "Could not classify: a person has to look at the System log."),
}


@dataclass
class Event:
    time: datetime
    id: int
    provider: str
    data: dict = field(default_factory=dict)


@dataclass
class RunEnd:
    boot_time: datetime          # when the boot that follows the run started
    verdict: str
    requested: str | None        # restart / power off, from 1074, if any
    soon_after_restart: bool     # this run itself began within 10 min of a clean restart
    detail: str


def _int(value, default=0) -> int:
    try:
        return int(str(value), 0)
    except (TypeError, ValueError):
        return default


def classify_end(events_in_run: list[Event], boot_event20: Event | None, event41: Event | None) -> str:
    """Decision table: how did the run that ended before this boot end?

    Row 1  Kernel-Power 41 with a bugcheck code          -> BUGCHECK
    Row 2  41 with a power-button press or long press    -> FORCED_OFF
    Row 3  41, no bugcheck, no button                    -> POWER_LOST
    Row 4  last shutdown good, 109 action restart        -> RESTART_CLEAN
    Row 5  last shutdown good, 109 action power-off      -> SHUTDOWN_CLEAN
    Row 6  anything else                                  -> UNKNOWN (escalate)
    """
    if event41 is not None:
        d = event41.data
        if _int(d.get("BugcheckCode")) != 0:
            return "BUGCHECK"
        if _int(d.get("PowerButtonTimestamp")) != 0 or str(d.get("LongPowerButtonPressDetected")).lower() == "true":
            return "FORCED_OFF"
        return "POWER_LOST"
    shutdown_good = boot_event20 is not None and str(boot_event20.data.get("LastShutdownGood")).lower() == "true"
    actions = [_int(e.data.get("ShutdownActionType"), -1) for e in events_in_run if e.id == 109]
    if shutdown_good and actions:
        if actions[-1] == RESTART_ACTION:
            return "RESTART_CLEAN"
        if actions[-1] in POWER_OFF_ACTIONS:
            return "SHUTDOWN_CLEAN"
    return "UNKNOWN"


def walk(events: list[Event], since: datetime) -> list[RunEnd]:
    """One RunEnd per boot at or after `since`, oldest first."""
    events = sorted(events, key=lambda e: e.time)
    boots = [e for e in events if e.id == 12 and "Kernel-General" in e.provider]
    results: list[RunEnd] = []
    previous_boot_time: datetime | None = None
    previous_verdict: str | None = None
    for boot in boots:
        start = previous_boot_time or datetime.min.replace(tzinfo=timezone.utc)
        if boot.time >= since:
            run = [e for e in events if start <= e.time < boot.time]
            near = [e for e in events if boot.time <= e.time <= boot.time + timedelta(minutes=2)]
            ev20 = next((e for e in near if e.id == 20 and "Kernel-Boot" in e.provider), None)
            ev41 = next((e for e in near if e.id == 41 and "Kernel-Power" in e.provider), None)
            verdict = classify_end(run, ev20, ev41)
            req = next((e.data.get("param5") for e in reversed(run) if e.id == 1074), None)
            soon = (previous_verdict == "RESTART_CLEAN" and previous_boot_time is not None
                    and boot.time - previous_boot_time <= SOON_AFTER_RESTART)
            detail = VERDICTS[verdict][1]
            if verdict in ("POWER_LOST", "FORCED_OFF", "BUGCHECK") and req:
                detail += f" A {req} had been requested and never finished: it went down during the shutdown."
            if soon:
                detail += " The run had started minutes after a clean restart."
            results.append(RunEnd(boot.time, verdict, req, soon, detail))
            previous_verdict = verdict
        previous_boot_time = boot.time
    return results


def exit_code(results: list[RunEnd]) -> int:
    if any(r.verdict == "UNKNOWN" for r in results):
        return 3
    if any(VERDICTS[r.verdict][0] is False and r.verdict != "SHUTDOWN_CLEAN" for r in results):
        return 2
    if any(r.verdict == "BUGCHECK" for r in results):
        return 2
    return 0


_PS = r"""
$s=[datetime]::Parse('%s').ToUniversalTime().AddHours(-1)
$ids=12,20,41,109,1074
Get-WinEvent -FilterHashtable @{LogName='System'; Id=$ids; StartTime=$s.ToLocalTime()} -ErrorAction SilentlyContinue |
 ForEach-Object { $x=[xml]$_.ToXml(); $d=@{}; $x.Event.EventData.Data | ForEach-Object { if($_.Name){ $d[$_.Name]=$_.'#text' } }
  if($_.Id -eq 1074){ $d=@{ param5=$d.param5; process=[IO.Path]::GetFileName(($d.param1 -split ' \(')[0]) } }
  [pscustomobject]@{ time=$_.TimeCreated.ToUniversalTime().ToString('o'); id=$_.Id; provider=$_.ProviderName; data=$d } } |
 ConvertTo-Json -Depth 4 -Compress
"""


def read_events_from_windows(since: datetime) -> list[dict]:
    out = subprocess.run(["powershell", "-NoProfile", "-Command", _PS % since.isoformat()],
                         capture_output=True, text=True, check=True).stdout.strip()
    if not out:
        return []
    raw = json.loads(out)
    return raw if isinstance(raw, list) else [raw]


def to_events(raw: list[dict]) -> list[Event]:
    return [Event(datetime.fromisoformat(r["time"].replace("Z", "+00:00")), int(r["id"]), r["provider"], r.get("data") or {})
            for r in raw]


def parse_since(text: str) -> datetime:
    dt = datetime.fromisoformat(text.replace("Z", "+00:00"))
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--since", required=True, help="UTC time, normally the last checkpoint or the restart request")
    ap.add_argument("--events", help="read events from this JSON file instead of the System log")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    since = parse_since(a.since)
    try:
        raw = json.load(open(a.events, encoding="utf-8")) if a.events else read_events_from_windows(since)
    except (OSError, subprocess.CalledProcessError, json.JSONDecodeError) as exc:
        print(f"NOT CHECKED: could not read events ({exc})")
        return 3
    results = walk(to_events(raw), since)
    if a.json:
        print(json.dumps([{"boot": r.boot_time.isoformat(), "verdict": r.verdict,
                           "came_back_by_itself": VERDICTS[r.verdict][0], "requested": r.requested,
                           "soon_after_restart": r.soon_after_restart, "detail": r.detail} for r in results], indent=2))
    else:
        if not results:
            print(f"No boot since {since.isoformat()}.")
        for r in results:
            print(f"{r.boot_time.isoformat()}  {r.verdict:<14} requested={r.requested or '-'}  {r.detail}")
    return exit_code(results)


if __name__ == "__main__":
    sys.exit(main())
