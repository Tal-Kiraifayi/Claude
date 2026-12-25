"""Tests for scripts/boot_classify.py: one per decision-table row, plus a walk.

Expected values come from the rows in classify_end()'s docstring, not from
running the code. The walk is a synthetic copy of one observed case: a clean
restart, then a power loss a minute into the new boot.
"""
import contextlib
import io
import json
import pathlib
import subprocess
import sys
import unittest
from datetime import datetime, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import boot_classify as bc  # noqa: E402

T = datetime(2026, 1, 1, tzinfo=timezone.utc)


def ev(id_, provider, **data):
    return bc.Event(T, id_, provider, {k: str(v) for k, v in data.items()})


E20_GOOD = ev(20, "Microsoft-Windows-Kernel-Boot", LastShutdownGood="true")
E20_BAD = ev(20, "Microsoft-Windows-Kernel-Boot", LastShutdownGood="false")
RESTART = ev(109, "Microsoft-Windows-Kernel-Power", ShutdownActionType=5)
POWEROFF = ev(109, "Microsoft-Windows-Kernel-Power", ShutdownActionType=6)


def e41(bug=0, button=0, long_press="false"):
    return ev(41, "Microsoft-Windows-Kernel-Power", BugcheckCode=bug, PowerButtonTimestamp=button,
              LongPowerButtonPressDetected=long_press)


class DecisionTable(unittest.TestCase):
    def test_row1_bugcheck(self):
        self.assertEqual(bc.classify_end([], E20_BAD, e41(bug=0x139)), "BUGCHECK")

    def test_row2_power_button_timestamp(self):
        self.assertEqual(bc.classify_end([], E20_BAD, e41(button=134383256157735644)), "FORCED_OFF")

    def test_row2_long_press(self):
        self.assertEqual(bc.classify_end([], E20_BAD, e41(long_press="true")), "FORCED_OFF")

    def test_row3_power_lost(self):
        self.assertEqual(bc.classify_end([RESTART], E20_BAD, e41()), "POWER_LOST")

    def test_row4_clean_restart(self):
        self.assertEqual(bc.classify_end([RESTART], E20_GOOD, None), "RESTART_CLEAN")

    def test_row5_clean_power_off(self):
        self.assertEqual(bc.classify_end([POWEROFF], E20_GOOD, None), "SHUTDOWN_CLEAN")

    def test_row6_no_match_escalates(self):
        self.assertEqual(bc.classify_end([], E20_GOOD, None), "UNKNOWN")
        self.assertEqual(bc.classify_end([RESTART], None, None), "UNKNOWN")

    def test_exit_codes(self):
        mk = lambda v: bc.RunEnd(T, v, None, False, "")
        self.assertEqual(bc.exit_code([mk("RESTART_CLEAN")]), 0)
        self.assertEqual(bc.exit_code([mk("SHUTDOWN_CLEAN")]), 0)
        self.assertEqual(bc.exit_code([mk("RESTART_CLEAN"), mk("POWER_LOST")]), 2)
        self.assertEqual(bc.exit_code([mk("BUGCHECK")]), 2)
        self.assertEqual(bc.exit_code([mk("POWER_LOST"), mk("UNKNOWN")]), 3)


class Walk(unittest.TestCase):
    """Read alone, the first boot says clean restart and the second says unclean; the walk needs both."""

    def setUp(self):
        Z = lambda s: datetime.fromisoformat(s).replace(tzinfo=timezone.utc)
        E = lambda t, i, p, **d: bc.Event(Z(t), i, p, {k: str(v) for k, v in d.items()})
        self.restart = [
            E("2026-01-01T10:01:30", 109, "Microsoft-Windows-Kernel-Power", ShutdownActionType=5),
            E("2026-01-01T10:01:45", 12, "Microsoft-Windows-Kernel-General"),
            E("2026-01-01T10:01:46", 20, "Microsoft-Windows-Kernel-Boot", LastShutdownGood="true"),
            E("2026-01-01T10:02:40", 7036, "Service Control Manager"),
        ]
        self.before = [
            E("2026-01-01T09:00:00", 12, "Microsoft-Windows-Kernel-General"),
            E("2026-01-01T10:00:00", 1074, "User32", param5="restart"),
            E("2026-01-01T10:00:20", 7036, "Service Control Manager"),   # services stopping: alive after the request
        ]
        self.lost = [
            E("2026-01-01T10:05:00", 12, "Microsoft-Windows-Kernel-General"),
            E("2026-01-01T10:05:01", 20, "Microsoft-Windows-Kernel-Boot", LastShutdownGood="false"),
            E("2026-01-01T10:05:10", 41, "Microsoft-Windows-Kernel-Power", BugcheckCode=0, PowerButtonTimestamp=0,
              LongPowerButtonPressDetected="false"),
        ]

    def test_clean_restart_then_power_lost(self):
        r = bc.walk(self.before + self.restart + self.lost, bc.parse_since("2026-01-01T09:59:00Z"))
        self.assertEqual([x.verdict for x in r], ["RESTART_CLEAN", "POWER_LOST"])
        self.assertEqual(r[0].requested, "restart")
        self.assertTrue(r[1].soon_after_restart)
        self.assertEqual(bc.exit_code(r), 2)

    def test_power_lost_during_requested_restart(self):
        r = bc.walk(self.before + self.lost, bc.parse_since("2026-01-01T09:59:00Z"))
        self.assertEqual((r[0].verdict, r[0].requested), ("POWER_LOST", "restart"))
        self.assertIn("never finished", r[0].detail)

    def test_since_does_not_change_context(self):
        ev = self.before + self.restart + self.lost
        early = bc.walk(ev, bc.parse_since("2026-01-01T09:59:00Z"))[-1]
        late = bc.walk(ev, bc.parse_since("2026-01-01T10:02:00Z"))
        self.assertEqual(len(late), 1)
        self.assertTrue(early.soon_after_restart)
        self.assertEqual(late[0].soon_after_restart, early.soon_after_restart)
        self.assertEqual(late[0].detail, early.detail)

    def test_no_boot_since(self):
        self.assertEqual(bc.walk(self.before + self.restart, bc.parse_since("2026-01-01T11:00:00Z")), [])


class Boundaries(unittest.TestCase):
    """Edges found in review: boots close together, an aborted request, an event from the wrong provider."""

    Z = staticmethod(lambda s: datetime.fromisoformat(s).replace(tzinfo=timezone.utc))

    def E(self, t, i, p, **d):
        return bc.Event(self.Z(t), i, p, {k: str(v) for k, v in d.items()})

    def boot(self, t, good):
        return [self.E(t, 12, "Microsoft-Windows-Kernel-General"),
                self.E(t, 20, "Microsoft-Windows-Kernel-Boot", LastShutdownGood=good)]

    def lost41(self, t):
        return self.E(t, 41, "Microsoft-Windows-Kernel-Power", BugcheckCode=0, PowerButtonTimestamp=0,
                      LongPowerButtonPressDetected="false")

    def test_boots_60s_apart_keep_their_own_41(self):
        ev = (self.boot("2026-01-01T09:00:00", "true")
              + [self.E("2026-01-01T09:59:50", 109, "Microsoft-Windows-Kernel-Power", ShutdownActionType=5)]
              + self.boot("2026-01-01T10:00:00", "true")
              + self.boot("2026-01-01T10:01:00", "false") + [self.lost41("2026-01-01T10:01:05")])
        r = bc.walk(ev, self.Z("2026-01-01T09:30:00"))
        self.assertEqual([x.verdict for x in r], ["RESTART_CLEAN", "POWER_LOST"])

    def test_aborted_request_is_not_in_progress(self):
        ev = (self.boot("2026-01-01T09:00:00", "true")
              + [self.E("2026-01-01T09:10:00", 1074, "User32", param5="restart"),
                 self.E("2026-01-01T09:10:30", 1075, "User32")]
              + self.boot("2026-01-01T12:00:00", "false") + [self.lost41("2026-01-01T12:00:05")])
        r = bc.walk(ev, self.Z("2026-01-01T11:00:00"))
        self.assertEqual((r[0].verdict, r[0].requested), ("POWER_LOST", None))
        self.assertNotIn("never finished", r[0].detail)

    def test_old_request_is_not_in_progress(self):
        ev = (self.boot("2026-01-01T09:00:00", "true")
              + [self.E("2026-01-01T09:10:00", 1074, "User32", param5="restart"),
                 self.E("2026-01-01T11:00:00", 109, "Microsoft-Windows-Kernel-Power", ShutdownActionType=4)]
              + self.boot("2026-01-01T12:00:00", "false") + [self.lost41("2026-01-01T12:00:05")])
        r = bc.walk(ev, self.Z("2026-01-01T11:30:00"))
        self.assertIsNone(r[0].requested)

    def test_request_with_nothing_after_it_is_not_in_progress(self):
        ev = (self.boot("2026-01-01T09:00:00", "true")
              + [self.E("2026-01-01T09:10:00", 1074, "User32", param5="restart")]
              + self.boot("2026-01-01T12:00:00", "false") + [self.lost41("2026-01-01T12:00:05")])
        r = bc.walk(ev, self.Z("2026-01-01T11:00:00"))
        self.assertEqual((r[0].verdict, r[0].requested), ("POWER_LOST", None))
        self.assertNotIn("during the shutdown", r[0].detail)
        self.assertIn("nothing shows", r[0].detail)

    def test_later_ordinary_event_clears_request(self):
        ev = (self.boot("2026-01-01T09:00:00", "true")
              + [self.E("2026-01-01T09:10:00", 1074, "User32", param5="restart"),
                 self.E("2026-01-01T11:00:00", 7036, "Service Control Manager")]
              + self.boot("2026-01-01T12:00:00", "false") + [self.lost41("2026-01-01T12:00:05")])
        r = bc.walk(ev, self.Z("2026-01-01T11:00:00"))
        self.assertIsNone(r[0].requested)
        self.assertNotIn("during the shutdown", r[0].detail)

    def test_event_41_does_not_say_who_powered_on(self):
        for v in ("POWER_LOST", "FORCED_OFF", "BUGCHECK", "UNKNOWN"):
            self.assertIsNone(bc.VERDICTS[v][0], v)
        self.assertTrue(bc.VERDICTS["RESTART_CLEAN"][0])
        self.assertFalse(bc.VERDICTS["SHUTDOWN_CLEAN"][0])

    def test_109_from_another_provider_is_ignored(self):
        run = [self.E("2026-01-01T09:59:50", 109, "Some-Other-Provider", ShutdownActionType=5)]
        good = self.E("2026-01-01T10:00:00", 20, "Microsoft-Windows-Kernel-Boot", LastShutdownGood="true")
        self.assertEqual(bc.classify_end(run, good, None), "UNKNOWN")


class InputValidation(unittest.TestCase):
    """Bad records print NOT CHECKED and exit 3; they do not raise."""

    def run_main(self, records):
        import contextlib, io, json, os, tempfile
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "e.json")
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(records, fh)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = bc.main(["--events", path, "--since", "2026-01-01T00:00:00Z"])
        return code, out.getvalue()

    def test_bad_records(self):
        good = {"time": "2026-01-01T10:00:00Z", "id": 12, "provider": "Microsoft-Windows-Kernel-General"}
        bad = [
            [{"id": 12, "provider": "p"}],                                   # no time
            [dict(good, id="x")],                                            # id not an integer
            [dict(good, id=True)],                                           # bool is not an id
            [dict(good, time="yesterday")],                                  # not a time
            [dict(good, provider=None)],
            [dict(good, data=[1])],
            ["text"],
            {"not": "a list"},
        ]
        for records in bad:
            code, out = self.run_main(records)
            self.assertEqual(code, 3, records)
            self.assertIn("NOT CHECKED", out)

    def test_good_record_still_works(self):
        code, _ = self.run_main([{"time": "2026-01-01T10:00:00Z", "id": 12, "provider": "Microsoft-Windows-Kernel-General",
                                  "data": {}}])
        self.assertEqual(code, 3)   # a boot with no evidence escalates: UNKNOWN


class LogQuery(unittest.TestCase):
    """A failed System log query is NOT CHECKED; only a query that matched nothing means no boot."""

    def run_main(self, returncode, stdout, stderr=""):
        done = subprocess.CompletedProcess([], returncode, stdout, stderr)
        out = io.StringIO()
        with mock.patch.object(bc.subprocess, "run", return_value=done), contextlib.redirect_stdout(out):
            return bc.main(["--since", "2026-01-01T00:00:00Z"]), out.getvalue()

    def test_query_failure_is_not_checked(self):
        code, out = self.run_main(1, "", "Access is denied")
        self.assertEqual(code, 3)
        self.assertIn("NOT CHECKED", out)
        self.assertIn("Access is denied", out)

    def test_no_output_is_not_checked(self):
        self.assertEqual(self.run_main(0, "")[0], 3)

    def test_no_matching_events_is_no_boot(self):
        code, out = self.run_main(0, "[]")
        self.assertEqual(code, 0)
        self.assertIn("No boot since", out)

    def test_repeated_event_counts_once(self):
        rows = [
            {"time": "2026-01-01T10:00:00Z", "id": 109, "provider": "Microsoft-Windows-Kernel-Power",
             "data": {"ShutdownActionType": "5"}},
            {"time": "2026-01-01T10:00:20Z", "id": 12, "provider": "Microsoft-Windows-Kernel-General", "data": {}},
            {"time": "2026-01-01T10:00:21Z", "id": 20, "provider": "Microsoft-Windows-Kernel-Boot",
             "data": {"LastShutdownGood": "true"}},
        ]
        code, out = self.run_main(0, json.dumps(rows + [rows[1]]))
        self.assertEqual((code, out.count("RESTART_CLEAN"), out.count("UNKNOWN")), (0, 1, 0))


if __name__ == "__main__":
    unittest.main()
