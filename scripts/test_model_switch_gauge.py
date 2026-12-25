# SPDX-License-Identifier: MIT
"""Tests for model_switch_gauge.py. Run: python scripts/test_model_switch_gauge.py

Expected values come from the decision table in standards/model-upgrade.md, section 3."""
import contextlib
import io
import json
import os
import tempfile
import unittest
from datetime import timedelta

from model_switch_gauge import (NO_SWITCH, NOT_CHECKED, SWITCH_NOW, WAIT, LastReply, decide,
                                instant, last_reply, main)

OLD, NEW = "claude-model-a", "claude-model-b"
NOW = instant("2026-01-01T12:00:00Z")


def reply(tokens, minutes_ago=1, model=OLD):
    return LastReply(NOW - timedelta(minutes=minutes_ago), model, tokens)


def judge(tokens, minutes_ago=1, model=OLD, role="long-lived", hold=False):
    return decide(reply(tokens, minutes_ago, model), NEW, role, hold, 200_000, 60, NOW)


class Table(unittest.TestCase):
    def test_row1_current_model_needs_nothing(self):
        self.assertEqual(judge(150_000, model=NEW).exit_code, NO_SWITCH)

    def test_row2_task_session_never_switches(self):
        self.assertEqual(judge(10_000, role="task").rule, "2 task session")

    def test_row3_hold_wins_over_a_cheap_moment(self):
        self.assertEqual(judge(10_000, hold=True).exit_code, WAIT)

    def test_row4_cold_cache_switches_now_whatever_the_size(self):
        verdict = judge(180_000, minutes_ago=120)
        self.assertEqual((verdict.rule, verdict.exit_code), ("4 cache cold", SWITCH_NOW))

    def test_row5_small_context_switches_now(self):
        self.assertEqual(judge(50_000).rule, "5 small context")  # exactly 25%

    def test_row6_near_compaction_waits(self):
        verdict = judge(150_000)  # exactly 75%
        self.assertEqual((verdict.rule, verdict.exit_code), ("6 near compaction", WAIT))

    def test_row7_middle_waits_for_a_boundary(self):
        self.assertEqual(judge(100_000).rule, "7 otherwise")


class Transcript(unittest.TestCase):
    def lines(self, *entries):
        return [json.dumps(entry) for entry in entries]

    def test_last_reply_sums_all_input_tokens(self):
        found = last_reply(self.lines(
            {"type": "assistant", "timestamp": "2026-01-01T10:00:00Z",
             "message": {"model": OLD, "usage": {"input_tokens": 1}}},
            {"type": "user", "timestamp": "2026-01-01T10:01:00Z", "message": {"content": "x"}},
            {"type": "assistant", "timestamp": "2026-01-01T10:02:00Z",
             "message": {"model": NEW, "usage": {"input_tokens": 5, "cache_read_input_tokens": 100,
                                                 "cache_creation_input_tokens": 20}}}))
        self.assertEqual(found, LastReply(instant("2026-01-01T10:02:00Z"), NEW, 125))

    def test_skips_non_objects_sidechains_and_zero_usage(self):
        found = last_reply(self.lines(
            [1, 2],
            {"type": "assistant", "timestamp": "2026-01-01T10:00:00Z",
             "message": {"model": OLD, "usage": {"input_tokens": 7}}},
            {"type": "assistant", "isSidechain": True, "timestamp": "2026-01-01T10:01:00Z",
             "message": {"model": NEW, "usage": {"input_tokens": 9}}},
            {"type": "assistant", "timestamp": "2026-01-01T10:02:00Z",
             "message": {"model": OLD, "usage": {"input_tokens": 0}}}))
        self.assertEqual(found, LastReply(instant("2026-01-01T10:00:00Z"), OLD, 7))

    def test_bad_usage_type_is_not_checked(self):
        entry = {"type": "assistant", "timestamp": "2026-01-01T10:00:00Z",
                 "message": {"model": OLD, "usage": {"input_tokens": {"x": 1}}}}
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as handle:
            handle.write(json.dumps(entry) + "\n")
            path = handle.name
        try:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(main(["--transcript", path, "--newest", NEW]), NOT_CHECKED)
        finally:
            os.unlink(path)

    def test_skips_bad_lines_and_entries_without_usage(self):
        found = last_reply(["not json", json.dumps({"type": "assistant", "message": {"model": OLD}})])
        self.assertIsNone(found)


class Cli(unittest.TestCase):
    def run_main(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = main(list(args))
        return code, out.getvalue()

    def test_damaged_line_after_the_last_reply_is_not_checked(self):
        good = json.dumps({"type": "assistant", "timestamp": "2026-01-01T11:59:00Z",
                           "message": {"model": OLD, "usage": {"input_tokens": 10_000}}})
        cut = good[:60]
        with self.assertRaises(ValueError):
            last_reply([good, cut])
        self.assertEqual(last_reply([cut, good, ""]).context_tokens, 10_000)  # an older damaged line is no matter
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()) as out:
            path = os.path.join(folder, "t.jsonl")
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(good + "\n" + cut)
            code = main(["--transcript", path, "--newest", NEW, "--now", "2026-01-01T12:00:00Z"])
        self.assertEqual(code, NOT_CHECKED)
        self.assertIn(f"NOT CHECKED: {path}: line 2, ", out.getvalue())

    def test_a_damaged_field_clears_when_a_later_reply_is_readable(self):
        def line(tokens, time="2026-01-01T11:59:00Z"):
            return json.dumps({"type": "assistant", "timestamp": time,
                               "message": {"model": OLD, "usage": {"input_tokens": tokens}}})
        good = line(10_000)
        for bad in (line("broken"), line(5, time=123), line(5, time="noon"), line(5).replace(": 5}", ": 1e999}")):
            self.assertEqual(last_reply([bad, good]).context_tokens, 10_000)
            with self.assertRaises(ValueError):
                last_reply([good, bad])

    def test_argument_errors_are_not_a_switch_signal(self):
        for args in ([], ["--transcript", "x", "--newest", NEW, "--window", "wide"]):
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as stop:
                main(args)
            self.assertEqual(stop.exception.code, NOT_CHECKED)

    def test_missing_transcript_is_not_checked(self):
        code, out = self.run_main("--transcript", "no-such-file.jsonl", "--newest", NEW)
        self.assertEqual(code, NOT_CHECKED)
        self.assertIn("NOT CHECKED", out)

    def test_empty_transcript_is_not_checked(self):
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as handle:
            path = handle.name
        try:
            self.assertEqual(self.run_main("--transcript", path, "--newest", NEW)[0], NOT_CHECKED)
        finally:
            os.unlink(path)

    def test_context_over_the_window_is_not_checked(self):
        entry = {"type": "assistant", "timestamp": "2026-01-01T11:59:00Z",
                 "message": {"model": OLD, "usage": {"input_tokens": 250_000}}}
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as handle:
            handle.write(json.dumps(entry) + "\n")
            path = handle.name
        try:
            code, out = self.run_main("--transcript", path, "--newest", NEW)
        finally:
            os.unlink(path)
        self.assertEqual(code, NOT_CHECKED)
        self.assertIn("--window", out)

    def test_end_to_end_small_context_switches_now(self):
        entry = {"type": "assistant", "timestamp": "2026-01-01T11:59:00Z",
                 "message": {"model": OLD, "usage": {"input_tokens": 30_000}}}
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as handle:
            handle.write(json.dumps(entry) + "\n")
            path = handle.name
        try:
            code, out = self.run_main("--transcript", path, "--newest", NEW,
                                      "--now", "2026-01-01T12:00:00Z")
        finally:
            os.unlink(path)
        self.assertEqual(code, SWITCH_NOW)
        self.assertIn("170000 to auto-compaction", out)
        self.assertIn("idle 1 min", out)

    def test_nothing_else_in_the_record_reaches_the_output(self):
        marker = "MADE-UP-SENSITIVE"
        good = {"type": "assistant", "timestamp": "2026-01-01T11:59:00Z", "cwd": marker, "credential": marker,
                "message": {"model": OLD, "content": [{"type": "text", "text": marker}],
                            "usage": {"input_tokens": 30_000, "note": marker}}}
        after_good = json.dumps(good) + "\n" + json.dumps(good)[:-1]
        bad_time = {**good, "timestamp": marker}
        bad_count = {**good, "message": {**good["message"], "usage": {"input_tokens": marker}}}
        cases = {"good": (json.dumps(good), SWITCH_NOW), "cut short": (json.dumps(good)[:-1], NOT_CHECKED),
                 "damaged after a good one": (after_good, NOT_CHECKED),
                 "bad time": (json.dumps(bad_time), NOT_CHECKED), "bad count": (json.dumps(bad_count), NOT_CHECKED)}
        for name, (line, expected) in cases.items():
            with self.subTest(name), tempfile.TemporaryDirectory() as folder:
                path = os.path.join(folder, "record.jsonl")
                with open(path, "w", encoding="utf-8") as handle:
                    handle.write(line + "\n")
                errors = io.StringIO()
                with contextlib.redirect_stderr(errors):
                    code, out = self.run_main("--transcript", path, "--newest", NEW, "--now", "2026-01-01T12:00:00Z")
                self.assertEqual(code, expected)
                self.assertNotIn(marker, out + errors.getvalue())


if __name__ == "__main__":
    unittest.main()
