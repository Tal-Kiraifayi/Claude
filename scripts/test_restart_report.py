# SPDX-License-Identifier: MIT
"""Tests for restart_report.py. Run: python scripts/test_restart_report.py"""
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from restart_report import undelivered, unsaved_worktrees

SINCE = "2026-01-01T00:00"


def sent(text, to="local_b", time="2026-01-01T10:00:00Z"):
    block = {"type": "tool_use", "name": "SendMessage", "input": {"to": to, "message": text, "summary": "s"}}
    return json.dumps({"type": "assistant", "timestamp": time, "message": {"content": [block]}})


def entry(kind, text, time="2026-01-01T10:01:00Z"):
    return json.dumps({"type": kind, "timestamp": time, "message": {"content": f"<from a>\n{text}\n</from>"}})


def texts(*transcripts):
    return [m["message"] for m in undelivered(transcripts, SINCE)]


class UndeliveredTest(unittest.TestCase):
    def test_a_message_nobody_received_is_listed(self):
        self.assertEqual(texts([sent("rule on 156")], []), ["rule on 156"])

    def test_a_received_message_is_not_listed(self):
        self.assertEqual(texts([sent("rule on 156")], [entry("user", "rule on 156")]), [])

    def test_a_message_received_in_the_middle_of_a_turn_is_not_listed(self):
        self.assertEqual(texts([sent("rule on 156")], [entry("attachment", "rule on 156")]), [])

    def test_a_message_that_only_reached_the_queue_is_listed(self):
        self.assertEqual(texts([sent("rule on 156")], [entry("queue-operation", "rule on 156")]), ["rule on 156"])

    def test_a_message_only_seen_in_command_output_is_listed(self):
        output = json.dumps({"type": "user", "timestamp": "2026-01-01T10:01:00Z", "message": {
            "content": [{"type": "tool_result", "content": "## Undelivered\nrule on 156"}]}})
        self.assertEqual(texts([sent("rule on 156")], [output]), ["rule on 156"])

    def test_quotes_newlines_and_accents_still_match(self):
        text = 'say "go"\nthen déploy → 1'
        self.assertEqual(texts([sent(text)], [entry("user", text)]), [])

    def test_older_messages_and_sub_agents_are_left_out(self):
        old = sent("old", time="2025-12-31T10:00:00Z")
        self.assertEqual(texts([old, sent("to a worker", to="a1b2")]), [])

    def test_oldest_first_and_a_broken_line_is_skipped(self):
        lines = [sent("two", time="2026-01-01T12:00:00Z"), '{"half', sent("one")]
        self.assertEqual(texts(lines), ["one", "two"])


class WorktreeTest(unittest.TestCase):
    def test_changed_files_and_unpushed_commits_are_counted(self):
        with tempfile.TemporaryDirectory() as folder:
            def git(*args):
                subprocess.run(["git", "-C", folder, "-c", "user.name=t", "-c", "user.email=t@example.com",
                                "-c", "commit.gpgsign=false", *args], check=True, capture_output=True)
            git("init", "-b", "work")
            git("commit", "--allow-empty", "-m", "local only")
            Path(folder, "draft.txt").write_text("x", encoding="utf-8")
            os.utime(Path(folder, "draft.txt"), (1, 1))
            os.utime(Path(folder, ".git", "logs", "HEAD"), (5, 5))
            [(_, *found)] = unsaved_worktrees(folder)
            self.assertEqual(found, ["work", 1, 1, 5])


if __name__ == "__main__":
    unittest.main()
