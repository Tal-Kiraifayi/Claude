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
from unittest import mock

from restart_report import NOTICE, instant, main, undelivered, unsaved_worktrees

SINCE = instant("2026-01-01T00:00:00Z")
BOSS, DESK, BUILDER = "local_boss", "local_desk", "local_builder"


def send(*calls, time="2026-01-01T10:00:00Z", ids=None):
    """One entry that sends each (recipient, text)."""
    blocks = [{"type": "tool_use", "id": ids and ids[n], "name": "SendMessage",
               "input": {"to": to, "message": text, "summary": "about it"}} for n, (to, text) in enumerate(calls)]
    return json.dumps({"type": "assistant", "timestamp": time, "message": {"content": blocks}})


def origin(text, sender=BOSS):
    """The app's record of a delivered message."""
    return {"kind": "peer", "from": sender, "name": "A", "body": text}


def arrived(text, time="2026-01-01T10:01:00Z", sender=BOSS, uuid=None):
    return entry("user", {"origin": origin(text, sender), "message": {"content": "as shown to the session"}}, time, uuid)


def entry(kind, fields, time="2026-01-01T10:01:00Z", uuid=None):
    return json.dumps({"type": kind, "timestamp": time, "uuid": uuid, **fields}, ensure_ascii=False)


def missing(**sessions):
    """Texts not received, given each session's transcript lines."""
    transcripts = [("local_" + name, lines) for name, lines in sessions.items()]
    return [(m.send.to, m.send.text) for m in undelivered(transcripts, SINCE)]


class UndeliveredTest(unittest.TestCase):
    def test_a_message_nobody_received_is_listed(self):
        self.assertEqual(missing(boss=[send((DESK, "rule on it"))], desk=[]), [(DESK, "rule on it")])

    def test_a_received_message_is_not_listed(self):
        text = 'say "go"\nthen déploy'
        self.assertEqual(missing(boss=[send((DESK, text))], desk=[arrived(text)]), [])

    def test_each_way_the_app_records_a_delivery_is_a_receipt(self):
        pipe = {**origin("rule on it"), "from": "a pipe", "fromSession": BOSS}
        ways = {
            "in the middle of a turn": entry("attachment", {"attachment": {"origin": origin("rule on it")}}),
            "several in one turn": entry("user", {"origin": {
                "kind": "peer", "from": BOSS, "members": [{"body": "another"}, {"body": "rule on it"}]}}),
            "with the app's notice": arrived("rule on it" + NOTICE + "\nfixed text"),
            "through a pipe": entry("user", {"origin": pipe}),
        }
        for way, receipt in ways.items():
            with self.subTest(way):
                self.assertEqual(missing(boss=[send((DESK, "rule on it"))], desk=[receipt]), [])

    def test_an_at_sign_the_app_replaced_does_not_matter(self):
        self.assertEqual(missing(boss=[send((DESK, "ask @codex"))], desk=[arrived("ask \uff20codex")]), [])

    def test_text_that_only_looks_like_a_delivery_is_no_receipt(self):
        shown = f'<cross-session-message from="{BOSS}">\nrule on it\n</cross-session-message>'
        others = {
            "quoted by a person": entry("user", {"message": {"content": [{"type": "text", "text": "I saw\n" + shown}]}}),
            "printed by a command": entry("user", {"message": {"content": [{"type": "tool_result", "content": shown}]}}),
            "quoted by another message": arrived("he said\n" + shown),
            "only queued": entry("queue-operation", {"content": shown, "origin": origin("rule on it")}),
            "from a person": entry("user", {"origin": {**origin("rule on it"), "kind": "human"}}),
        }
        for kind, line in others.items():
            with self.subTest(kind):
                self.assertEqual(missing(boss=[send((DESK, "rule on it"))], desk=[line]), [(DESK, "rule on it")])

    def test_a_message_that_itself_holds_the_notice_is_matched_whole(self):
        short, long = "before", "before" + NOTICE + "after"
        self.assertEqual(missing(boss=[send((DESK, long))], desk=[arrived(long)]), [])
        found = undelivered([(BOSS, [send((DESK, short), (DESK, long), ids=["1", "2"])]), (DESK, [arrived(long)])], SINCE)
        self.assertEqual([(m.send.text, m.certain) for m in found], [(short, False)])

    def test_a_receipt_counts_only_for_its_own_recipient(self):
        lines = [send((DESK, "go")), send((BUILDER, "go"), time="2026-01-01T10:00:30Z")]
        self.assertEqual(missing(boss=lines, desk=[], builder=[arrived("go")]), [(DESK, "go")])

    def test_a_receipt_counts_only_for_its_own_sender(self):
        self.assertEqual(missing(boss=[send((DESK, "go"))], desk=[arrived("go", sender=BUILDER)], builder=[]), [(DESK, "go")])

    def test_a_receipt_from_before_the_send_does_not_count(self):
        early = arrived("go", time="2026-01-01T09:00:00Z")
        self.assertEqual(missing(boss=[send((DESK, "go"))], desk=[early]), [(DESK, "go")])

    def test_a_receipt_at_the_same_instant_leaves_the_send_unclear(self):
        desk = [arrived("go", time="2026-01-01T10:00:00.0000001Z")]
        found = undelivered([(BOSS, [send((DESK, "go"), time="2026-01-01T10:00:00.0000009Z")]), (DESK, desk)], SINCE)
        self.assertEqual([m.certain for m in found], [False])

    def test_two_sends_in_one_entry_are_both_listed(self):
        self.assertEqual(missing(boss=[send((DESK, "one"), (DESK, "two"), ids=["1", "2"])], desk=[]),
                         [(DESK, "one"), (DESK, "two")])

    def test_one_receipt_for_the_same_text_sent_twice_leaves_one_unclear(self):
        sends = [send((DESK, "go"), ids=["1"]), send((DESK, "go"), time="2026-01-01T11:00:00Z", ids=["2"])]
        found = undelivered([(BOSS, sends), (DESK, [arrived("go", time="2026-01-01T12:00:00Z")])], SINCE)
        self.assertEqual([m.certain for m in found], [False])

    def test_history_copied_into_a_fork_counts_once(self):
        sent, received = send((DESK, "go"), ids=["1"]), arrived("go", uuid="r1")
        self.assertEqual(missing(boss=[sent], fork=[sent], desk=[received]), [])
        again = send((DESK, "go"), time="2026-01-01T10:00:30Z", ids=["2"])
        self.assertEqual(missing(boss=[sent, again], desk=[received], fork=[received]), [(DESK, "go")])

    def test_a_copied_send_without_a_call_id_is_known_by_its_entry(self):
        sent = entry("assistant", json.loads(send((DESK, "go"))), "2026-01-01T10:00:00Z", "e1")
        sent = json.dumps({**json.loads(sent), "uuid": "e1"})
        self.assertEqual(missing(boss=[sent], fork=["{}", sent], desk=[arrived("go")]), [])

    def test_two_messages_under_one_call_id_are_both_kept(self):
        lines = [send((DESK, "one"), ids=["1"]), send((DESK, "two"), ids=["1"])]
        self.assertEqual(missing(boss=lines, desk=[arrived("one")]), [(DESK, "two")])

    def test_sessions_that_are_not_covered_are_left_out(self):
        self.assertEqual(missing(boss=[send(("local_other", "private"), ("worker", "task"))], desk=[]), [])

    def test_times_are_compared_as_instants(self):
        late, old = send((DESK, "late"), time="2025-12-31T19:30:00-05:00"), send((DESK, "old"), time="2026-01-01T00:30:00+02:00")
        self.assertEqual(missing(boss=[late, old], desk=[]), [(DESK, "late")])

    def test_malformed_entries_are_skipped(self):
        odd = ['{"half', "[]", '{"type": "user", "message": "text", "timestamp": null}',
               send((DESK, "no real time"), time="0001-01-01T00:00:00+01:00"),
               entry("assistant", {"message": {"content": [{"type": "tool_use", "name": "SendMessage", "input": 5}]}}),
               entry("user", {"origin": {"kind": "peer", "members": [7, {"body": None}]}}),
               entry("user", {"origin": origin("other", sender=["odd"])}, uuid={"odd": 1}),
               send((DESK, "odd id"), ids=[["odd"]])]
        self.assertEqual(missing(boss=[*odd, send((DESK, "still found"))], desk=odd[-2:-1]),
                         [(DESK, "odd id"), (DESK, "still found")])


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

    def test_a_rename_seen_only_in_the_worktree_is_one_change(self):
        Path(self.folder, "kept.txt").rename(Path(self.folder, "renamed.txt"))
        git(self.folder, "add", "--intent-to-add", "renamed.txt")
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

    def transcripts(self, boss, desk=""):
        Path(self.root, "project").mkdir(exist_ok=True)
        for name, text in (("aaaaaaaa-1", boss), ("bbbbbbbb-2", desk)):
            Path(self.root, "project", name + ".jsonl").write_text(text, encoding="utf-8")
        return ("--transcripts", str(self.root), "--session", BOSS + "=aaaaaaaa", "--session", DESK + "=bbbbbbbb")

    def test_a_lost_message_is_named_by_its_line_and_never_quoted(self):
        lost = send((DESK, "SECRET TEXT")).replace("about it", "SECRET SUMMARY")
        other = entry("user", {"cwd": "SECRET FOLDER", "message": {"content": "SECRET TURN"}})
        ask = self.transcripts("\n" + other + "\n" + lost)  # a blank line counts: the number is the file's own
        status, output = self.run_report(*ask)
        self.assertEqual(status, 0)
        self.assertIn("1 found, among 2 sessions. There can be more", output)
        self.assertIn("local_boss to local_desk: line 3 of the transcript of local_boss", output)
        self.assertNotIn("SECRET", output)

    def test_a_damaged_record_is_named_by_its_line_and_never_quoted(self):
        cut_short = send((DESK, "SECRET TEXT"))[:-1]
        undated = send((DESK, "SECRET TEXT"), time="SECRET TIME")
        for line in (cut_short, undated):
            with self.subTest(line[:20]), tempfile.TemporaryDirectory() as folder:
                Path(folder, "project").mkdir()
                Path(folder, "project", "aaaaaaaa-1.jsonl").write_text(send((BUILDER, "x")) + "\n" + line + "\n",
                                                                       encoding="utf-8")
                status, output = self.run_report("--transcripts", folder, "--session", BOSS + "=aaaaaaaa")
                self.assertEqual(status, 3)
                self.assertIn("1 damaged record in local_boss, first at line 2", output)
                self.assertNotIn("SECRET", output)

    def test_finding_nothing_is_never_reported_as_proof(self):
        status, output = self.run_report(*self.transcripts(send((DESK, "go")), arrived("go")))
        self.assertEqual(status, 0)
        self.assertIn("none found, among 2 sessions. This is not proof", output)

    def test_the_app_s_internal_copy_of_a_send_is_neither_a_send_nor_damage(self):
        copy = json.dumps({**json.loads(send((DESK, "go"), time=None)), "type": "api-request-blob"})
        status, output = self.run_report(*self.transcripts(copy))
        self.assertEqual(status, 0)
        self.assertIn("none found", output)

    def test_a_damaged_record_is_reported_as_not_checked(self):
        damaged = {"cut short": send((DESK, "go"))[:-1], "sent at no known time": send((DESK, "go"), time=None)}
        for kind, line in damaged.items():
            with self.subTest(kind):
                Path(self.root, "project", "aaaaaaaa-1.jsonl").unlink(missing_ok=True)
                status, output = self.run_report(*self.transcripts(line + "\n"))
                self.assertEqual(status, 3)
                self.assertIn("NOT CHECKED: 1 damaged record in local_boss", output)

    def test_an_unclear_message_is_marked_and_the_report_is_partial(self):
        sends = send((DESK, "go"), (DESK, "go"), ids=["1", "2"])
        status, output = self.run_report(*self.transcripts(sends, arrived("go")))
        self.assertEqual(status, 3)
        self.assertIn("1 found", output)
        self.assertIn("UNCLEAR", output)

    def test_a_line_separator_inside_a_message_does_not_break_the_entry(self):
        text = "one two"
        sent = send((DESK, text)).replace("\\u2028", " ")
        self.assertIn(" ", sent)
        self.assertIn("1 found", self.run_report(*self.transcripts(sent))[1])

    def test_transcripts_that_cannot_be_read_are_not_checked_rather_than_empty(self):
        ask = self.transcripts("")
        denied = mock.patch("restart_report.os.scandir", side_effect=PermissionError)
        cases = {"no folder": ask[:1] + (str(self.root / "gone"),) + ask[2:],
                 "no such transcript": ask[:-1] + (DESK + "=cccccccc",),
                 "one session named twice": ask + ("--session", BOSS + "=bbbbbbbb"),
                 "one transcript named twice": ask + ("--session", BUILDER + "=aaaaaaaa")}
        with denied:
            self.assert_not_checked(*self.run_report(*ask))
        for case, arguments in cases.items():
            with self.subTest(case):
                self.assert_not_checked(*self.run_report(*arguments))

    def assert_not_checked(self, status, output):
        self.assertEqual(status, 3)
        self.assertIn("NOT CHECKED", output)
        self.assertNotIn("none found", output)

    def test_no_session_named_is_not_checked(self):
        self.assertEqual(self.run_report()[0], 3)

    def test_a_folder_that_is_no_repository_does_not_stop_the_report(self):
        status, output = self.run_report("--repo", str(self.root), "--port", "1")
        self.assertEqual(status, 3)
        self.assertIn("NOT CHECKED (CalledProcessError)", output)
        self.assertIn("- 1: NOTHING IS LISTENING", output)

    def test_a_bad_port_or_time_is_refused_before_anything_is_read(self):
        for bad in (("--port", "65536"), ("--since", "yesterday"), ("--session", DESK),
                    ("--session", DESK + "=C:/Users/someone/file")):
            with self.subTest(bad), contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                self.run_report(*bad)


if __name__ == "__main__":
    unittest.main()
