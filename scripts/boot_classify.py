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
Exit: 0 nothing unexpected (every boot came back by itself, or followed a
requested power-off); 2 power lost, forced off or a crash; 3 a run could not be
classified (a person has to look).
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
BOOT_EVIDENCE_WINDOW = timedelta(minutes=2)   # 20 and 41 are written in the first seconds of a boot
REQUEST_WINDOW = timedelta(minutes=30)        # the machine must be seen alive within this long after a 1074 for it to be "in progress"
POWER = "Kernel-Power"
USER32 = "User32"

# Verdict codes. The first field, "came_back_by_itself", is True or False only where
# separate evidence shows who started the machine: a clean restart (Windows restarted
# itself) or a clean power-off (a person had to power on). Event 41 does not show who
# powered the machine on: Microsoft's Event 41 guide (Scenario 3) says automatic resets
# can carry BugcheckCode=0 and PowerButtonTimestamp=0. So those verdicts stay None.
VERDICTS = {
    "RESTART_CLEAN": (True, "Programmatic restart: Windows shut down cleanly and came back by itself."),
    # Not yet seen on a real log (Fast Startup was on in the 95-day sample); confirm at the next planned power-off.
    "SHUTDOWN_CLEAN": (False, "Clean power-off was requested; someone powered the machine on (expected)."),
    "POWER_LOST": (None, "The machine went off without a clean shutdown, with no crash and no button press "
                         "recorded. Who powered it back on is not shown by this log."),
    "FORCED_OFF": (None, "The machine ended without a clean shutdown and a power-button press was recorded. "
                         "Who powered it back on is not shown by this log."),
    "BUGCHECK": (None, "Windows crashed (bugcheck). Whether it restarted by itself is not shown by this log."),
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
    actions = [_int(e.data.get("ShutdownActionType"), -1) for e in events_in_run if e.id == 109 and POWER in e.provider]
    if shutdown_good and actions:
        if actions[-1] == RESTART_ACTION:
            return "RESTART_CLEAN"
        if actions[-1] in POWER_OFF_ACTIONS:
            return "SHUTDOWN_CLEAN"
    return "UNKNOWN"


def _request_state(run: list[Event]) -> tuple[str | None, str | None]:
    """(request, note). The restart or power-off asked for (1074) is "in progress" only if the machine was
    seen alive after it, within REQUEST_WINDOW. The age is measured against the latest other event in the
    run, never against the request itself. No such event: the age is unknown and no claim is made.
    An abort (1075) after the request clears it."""
    for i in range(len(run) - 1, -1, -1):
        e = run[i]
        if e.id == 1075 and USER32 in e.provider:
            return None, None
        if e.id == 1074 and USER32 in e.provider:
            later = [x.time for x in run[i + 1:] if not (x.id == 1074 and USER32 in x.provider)]
            if not later:
                return None, "A shutdown request was logged, but nothing shows how long the machine ran after it."
            if max(later) - e.time <= REQUEST_WINDOW:
                return e.data.get("param5"), None
            return None, None
    return None, None


def walk(events: list[Event], since: datetime) -> list[RunEnd]:
    """One RunEnd per boot at or after `since`, oldest first. Every boot in `events` is classified, so a
    boot's context (the boot before it) does not depend on `since`."""
    events = sorted(events, key=lambda e: e.time)
    boots = [e for e in events if e.id == 12 and "Kernel-General" in e.provider]
    results: list[RunEnd] = []
    previous_boot_time: datetime | None = None
    previous_verdict: str | None = None
    for i, boot in enumerate(boots):
        next_boot = boots[i + 1].time if i + 1 < len(boots) else None
        start = previous_boot_time or datetime.min.replace(tzinfo=timezone.utc)
        run = [e for e in events if start <= e.time < boot.time]
        limit = boot.time + BOOT_EVIDENCE_WINDOW
        if next_boot is not None:
            limit = min(limit, next_boot)
        near = [e for e in events if boot.time <= e.time < limit]
        ev20 = next((e for e in near if e.id == 20 and "Kernel-Boot" in e.provider), None)
        ev41 = next((e for e in near if e.id == 41 and POWER in e.provider), None)
        verdict = classify_end(run, ev20, ev41)
        req, note = _request_state(run)
        soon = (previous_verdict == "RESTART_CLEAN" and previous_boot_time is not None
                and boot.time - previous_boot_time <= SOON_AFTER_RESTART)
        previous_verdict = verdict
        previous_boot_time = boot.time
        if boot.time < since:      # classified for context, not reported
            continue
        detail = VERDICTS[verdict][1]
        if verdict in ("POWER_LOST", "FORCED_OFF", "BUGCHECK"):
            if req:
                detail += f" A {req} had been requested and never finished: it went down during the shutdown."
            elif note:
                detail += " " + note
        if soon:
            detail += " The run had started minutes after a clean restart."
        results.append(RunEnd(boot.time, verdict, req, soon, detail))
    return results


def exit_code(results: list[RunEnd]) -> int:
    """Based on the verdict, never on the nullable came_back_by_itself flag."""
    if any(r.verdict == "UNKNOWN" for r in results):
        return 3
    if any(r.verdict in ("POWER_LOST", "FORCED_OFF", "BUGCHECK") for r in results):
        return 2
    return 0


LOOKBACK_HOURS = 24   # earlier boots are read so each boot's context does not depend on --since

# Liveness: the filtered ids above rarely show when the machine last ran. For each boot the query also
# returns the newest System event of any id before it, so a 1074 request has an independent age. The end
# of that query is 1 ms before the boot: its bound is inclusive and rounded to milliseconds.
# Only "no events matched" counts as empty. Any other read error ends the script with an error.
_PS = r"""
$ErrorActionPreference='Stop'
[Console]::OutputEncoding=[Text.Encoding]::UTF8
function Find-Event($filter,$max){
  try { Get-WinEvent -FilterHashtable $filter -MaxEvents $max }
  catch { if($_.FullyQualifiedErrorId -notlike 'NoMatchingEventsFound*'){ throw } } }
$s=[datetime]::Parse('%s').ToUniversalTime().AddHours(-%d)
$ids=12,20,41,109,1074,1075
function ConvertTo-Row($e){ $x=[xml]$e.ToXml(); $d=@{}; $x.Event.EventData.Data | ForEach-Object { if($_.Name){ $d[$_.Name]=$_.'#text' } }
  if($e.Id -eq 1074){ $d=@{ param5=$d.param5; process=[IO.Path]::GetFileName(($d.param1 -split ' \(')[0]) } }
  [pscustomobject]@{ time=$e.TimeCreated.ToUniversalTime().ToString('o'); id=$e.Id; provider=$e.ProviderName; data=$d } }
$rows=@(Find-Event @{LogName='System'; Id=$ids; StartTime=$s.ToLocalTime()} ([int]::MaxValue) | ForEach-Object { ConvertTo-Row $_ })
$alive=@(foreach($b in ($rows | Where-Object { $_.id -eq 12 })){
  $t=[datetime]::Parse($b.time,$null,'RoundtripKind').ToLocalTime()
  Find-Event @{LogName='System'; StartTime=$t.AddDays(-1); EndTime=$t.AddMilliseconds(-1)} 1 | ForEach-Object { ConvertTo-Row $_ } })
ConvertTo-Json -InputObject @($rows + $alive) -Depth 4 -Compress
"""


def read_events_from_windows(since: datetime) -> list[dict]:
    done = subprocess.run(["powershell", "-NoProfile", "-Command", _PS % (since.isoformat(), LOOKBACK_HOURS)],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = done.stdout.strip()
    if done.returncode != 0 or not out:   # the script prints [] when nothing matched
        reason = (done.stderr.strip().splitlines() or ["no output"])[0]
        raise OSError(f"the System log query failed: {reason}")
    raw = json.loads(out)
    return raw if isinstance(raw, list) else [raw]


class BadEvent(ValueError):
    """An input record is not shaped like an event."""


def _to_event(i: int, r) -> Event:
    if not isinstance(r, dict):
        raise BadEvent(f"record {i} is not an object")
    t, id_, prov, data = r.get("time"), r.get("id"), r.get("provider"), r.get("data")
    if not isinstance(t, str):
        raise BadEvent(f"record {i}: time missing or not text")
    if isinstance(id_, bool) or not isinstance(id_, int):
        raise BadEvent(f"record {i}: id missing or not an integer")
    if not isinstance(prov, str):
        raise BadEvent(f"record {i}: provider missing or not text")
    if data is not None and not isinstance(data, dict):
        raise BadEvent(f"record {i}: data is not an object")
    try:
        when = parse_since(t)
    except ValueError:
        raise BadEvent(f"record {i}: time is not an ISO 8601 time") from None
    return Event(when, id_, prov, data or {})


def to_events(raw) -> list[Event]:
    if not isinstance(raw, list):
        raise BadEvent("input is not a list of events")
    events: list[Event] = []
    for i, r in enumerate(raw):
        e = _to_event(i, r)
        if e not in events:   # the liveness query can return an event the main query already did
            events.append(e)
    return events


def parse_since(text: str) -> datetime:
    dt = datetime.fromisoformat(text.replace("Z", "+00:00"))
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--since", required=True, help="UTC time, normally the last checkpoint or the restart request")
    ap.add_argument("--events", help="read events from this JSON file instead of the System log")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        since = parse_since(a.since)
    except ValueError as exc:
        print(f"NOT CHECKED: --since is not a time ({exc})")
        return 3
    try:
        if a.events:
            with open(a.events, encoding="utf-8") as fh:
                raw = json.load(fh)
        else:
            raw = read_events_from_windows(since)
        events = to_events(raw)
    except (OSError, ValueError) as exc:   # JSONDecodeError and BadEvent are ValueErrors
        print(f"NOT CHECKED: could not read events ({exc})")
        return 3
    results = walk(events, since)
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
