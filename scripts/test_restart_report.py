# SPDX-License-Identifier: MIT
"""Tests for restart_report.py. Run: python scripts/test_restart_report.py"""
import contextlib
import io
import json
import os
import subprocess
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from restart_report import NOTICE, instant, main, undelivered, unsaved_worktrees

SINCE = instant("2026-01-01T00:00:00Z")
DESK = "local_desk"


def send(*calls, time="2026-01-01T10:00:00Z"):
    blocks = [{"type": "tool_use", "name": "SendMessage", "input": {"to": to, "message": text, "summary": "about it"}}
              for to, text in calls]
    return json.dumps({"type": "assistant", "timestamp": time, "message": {"content": blocks}})


def wrapped(text):
    return f'Another session:\n<cross-session-message from="local_a" from-name="A">\n{text}\n</cross-session-message>\n'


def arrived(text, time="2026-01-01T10:01:00Z"):
    return json.dumps({"type": "user", "timestamp": time, "message": {"content": wrapped(text)}})


def missing(*lines):
    return [m.text for m in undelivered([("sender", lines)], SINCE, {DESK})]


class UndeliveredTest(unittest.TestCase):
    def test_a_message_nobody_received_is_listed(self):
        self.assertEqual(missing(send((DESK, "rule on it"))), ["rule on it"])

    def test_a_received_message_is_not_listed(self):
        self.assertEqual(missing(send((DESK, 'say "go"\nthen déploy')), arrived('say "go"\nthen déploy')), [])

    def test_the_notice_the_app_adds_does_not_matter(self):
        self.assertEqual(missing(send((DESK, "rule on it")), arrived("rule on it" + NOTICE + "\nquoted")), [])

    def test_a_message_received_in_the_middle_of_a_turn_is_not_listed(self):
        mid_turn = json.dumps({"type": "attachment", "timestamp": "2026-01-01T10:01:00Z",
                               "attachment": {"type": "queued_command", "prompt": wrapped("rule on it")}})
        self.assertEqual(missing(send((DESK, "rule on it")), mid_turn), [])

    def test_a_message_that_only_reached_the_queue_is_listed(self):
        queued = json.dumps({"type": "queue-operation", "timestamp": "2026-01-01T10:01:00Z",
                             "content": wrapped("rule on it")})
        self.assertEqual(missing(send((DESK, "rule on it")), queued), ["rule on it"])

    def test_a_message_only_printed_by_a_command_is_listed(self):
        printed = json.dumps({"type": "user", "timestamp": "2026-01-01T10:01:00Z", "message": {
            "content": [{"type": "tool_result", "content": wrapped("rule on it")}]}})
        self.assertEqual(missing(send((DESK, "rule on it")), printed), ["rule on it"])

    def test_the_text_inside_another_message_is_no_receipt(self):
        self.assertEqual(missing(send((DESK, "go")), arrived("we agreed long ago")), ["go"])

    def test_two_sends_in_one_entry_are_both_listed(self):
        self.assertEqual(missing(send((DESK, "one"), (DESK, "two"))), ["one", "two"])

    def test_the_same_text_sent_twice_needs_two_receipts(self):
        again = send((DESK, "go"), time="2026-01-01T11:00:00Z")
        self.assertEqual(missing(send((DESK, "go")), again, arrived("go")), ["go"])

    def test_other_sessions_are_left_out(self):
        self.assertEqual(missing(send(("local_other", "private"), ("worker", "task"))), [])

    def test_times_are_compared_as_instants(self):
        self.assertEqual(missing(send((DESK, "late"), time="2025-12-31T19:30:00-05:00")), ["late"])
        self.assertEqual(missing(send((DESK, "old"), time="2026-01-01T00:30:00+02:00")), [])

    def test_malformed_entries_are_skipped(self):
        odd = ['{"half', "[]", '{"type": "user", "message": "text", "timestamp": null}',
               '{"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "SendMessage", "input": 5}]}}']
        self.assertEqual(missing(*odd, send((DESK, "still found"))), ["still found"])


def git(folder, *args):
    subprocess.run(["git", "-C", folder, "-c", "user.name=t", "-c", "user.email=t@example.com",
                    "-c", "commit.gpgsign=false", *args], check=True, capture_output=True)


class WorktreeTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = folder.name
        git(self.folder, "init", "-b", "work")
        self.write("kept.txt")
        git(self.folder, "add", "-A")
        git(self.folder, "commit", "-m", "local only")

    def write(self, name):
        path = Path(self.folder, name)
        path.parent.mkdir(exist_ok=True)
        path.write_text("x", encoding="utf-8")
        return path

    def only_tree(self):
        [tree] = unsaved_worktrees(self.folder)
        return tree

    def test_changed_files_and_unpushed_commits_are_counted(self):
        os.utime(self.write("new folder/draft é.txt"), (1, 1))
        os.utime(Path(self.folder, ".git", "logs", "HEAD"), (5, 5))
        self.assertEqual(self.only_tree()[1:], ("work", 1, 1, datetime.fromtimestamp(5, timezone.utc)))

    def test_a_rename_is_one_change(self):
        git(self.folder, "mv", "kept.txt", "renamed.txt")
        self.assertEqual(self.only_tree().changed, 1)

    def test_a_deleted_file_leaves_the_time_unknown(self):
        Path(self.folder, "kept.txt").unlink()
        self.assertIsNone(self.only_tree().touched)


class CommandLineTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def run_report(self, *arguments):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            status = main(["--since", "2026-01-01T00:00Z", *arguments])
        return status, output.getvalue()

    def test_message_text_is_printed_only_when_asked_for(self):
        Path(self.root, "project").mkdir()
        Path(self.root, "project", "abcdef123456.jsonl").write_text(send((DESK, "SECRET TEXT")), encoding="utf-8")
        ask = ("--transcripts", str(self.root), "--session", DESK)
        status, output = self.run_report(*ask)
        self.assertEqual(status, 0)
        self.assertIn("1 undelivered, 1 transcripts read", output)
        self.assertIn("from transcript abcdef12, to local_desk: about it", output)
        self.assertNotIn("SECRET TEXT", output)
        self.assertIn("SECRET TEXT", self.run_report(*ask, "--full")[1])

    def test_a_missing_folder_is_not_checked_rather_than_empty(self):
        status, output = self.run_report("--transcripts", str(self.root / "gone"), "--session", DESK)
        self.assertEqual(status, 3)
        self.assertIn("NOT CHECKED", output)
        self.assertNotIn("0 undelivered", output)

    def test_no_session_named_is_not_checked(self):
        self.assertEqual(self.run_report()[0], 3)

    def test_a_folder_that_is_no_repository_does_not_stop_the_report(self):
        status, output = self.run_report("--repo", str(self.root), "--port", "1")
        self.assertEqual(status, 3)
        self.assertIn("NOT CHECKED (CalledProcessError)", output)
        self.assertIn("- 1: NOTHING IS LISTENING", output)

    def test_a_bad_port_or_time_is_refused_before_anything_is_read(self):
        for bad in (("--port", "65536"), ("--since", "yesterday")):
            with self.subTest(bad), contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                self.run_report(*bad)


if __name__ == "__main__":
    unittest.main()
