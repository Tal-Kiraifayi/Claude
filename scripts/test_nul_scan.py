"""Tests for scripts/nul_scan.py. Expected values come from its docstring's rules, not from running it."""
import contextlib
import io
import os
import pathlib
import sys
import tempfile
import unittest
from unittest import mock
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[0]))
import nul_scan as ns  # noqa: E402


class NulScan(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.tmp.name)
        self.now = datetime.now(timezone.utc)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, rel, data, age=timedelta(0)):
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
        t = (self.now - age).timestamp()
        os.utime(p, (t, t))
        return p

    def run_scan(self, since_age=timedelta(minutes=5), skip=frozenset({"_quarantine"})):
        return ns.scan([str(self.root)], self.now - since_age, None, set(skip))

    def test_all_nul_file_in_window_is_a_hit(self):
        p = self.write("a/settings.toml", b"\0" * 14627)
        hits, checked, *_ = self.run_scan()
        self.assertEqual([h.path for h in hits], [str(p)])
        self.assertEqual(checked, 1)

    def test_file_with_any_nonzero_byte_is_not_a_hit(self):
        self.write("b.json", b"\0" * 5000 + b"x")
        self.assertEqual(self.run_scan()[0], [])

    def test_empty_file_is_not_checked(self):
        self.write("c.lock", b"")
        hits, checked, *_ = self.run_scan()
        self.assertEqual((hits, checked), ([], 0))

    def test_file_written_before_since_is_ignored(self):
        self.write("old.bin", b"\0" * 10, age=timedelta(hours=1))
        self.assertEqual(self.run_scan()[0], [])

    def test_quarantine_folder_is_skipped(self):
        self.write("_quarantine/cache.json", b"\0" * 10)
        self.assertEqual(self.run_scan()[0], [])

    def test_file_larger_than_one_chunk(self):
        self.write("big.pma", b"\0" * (ns.CHUNK * 2 + 7))
        self.assertEqual(len(self.run_scan()[0]), 1)

    def test_exit_codes(self):
        self.assertEqual(ns.main(["--since", self.now.isoformat(), "--root", str(self.root)]), 0)
        self.write("z.bin", b"\0" * 3)
        since = (self.now - timedelta(minutes=1)).isoformat()
        self.assertEqual(ns.main(["--since", since, "--root", str(self.root)]), 2)
        self.assertEqual(ns.main(["--since", since, "--root", str(self.root / "missing")]), 3)

    def test_default_until_is_now(self):
        self.write("future.bin", b"\0" * 4, age=timedelta(hours=-2))   # mtime two hours ahead
        since = (self.now - timedelta(minutes=1)).isoformat()
        self.assertEqual(ns.main(["--since", since, "--root", str(self.root)]), 0)
        until = (self.now + timedelta(hours=3)).isoformat()
        self.assertEqual(ns.main(["--since", since, "--until", until, "--root", str(self.root)]), 2)

    def test_enumeration_failure_is_not_clean(self):
        since = (self.now - timedelta(minutes=1)).isoformat()
        with mock.patch.object(ns.os, "scandir", side_effect=PermissionError("denied")):
            hits, checked, locked, unreadable = self.run_scan()
            self.assertEqual(unreadable, [str(self.root)])
            self.assertEqual(ns.main(["--since", since, "--root", str(self.root)]), 3)

    def test_stat_failure_is_not_clean(self):
        class Entry:
            name, path = "f.bin", str(self.root / "f.bin")
            is_symlink = is_junction = lambda self: False
            is_dir = lambda self, follow_symlinks=True: False
            def stat(self, follow_symlinks=True):
                raise PermissionError("denied")
        real = os.scandir
        def fake(top):
            return [Entry()] if top == str(self.root) else real(top)
        with mock.patch.object(ns.os, "scandir", side_effect=fake):
            self.assertEqual(self.run_scan()[3], [str(self.root / "f.bin")])
            self.assertEqual(ns.main(["--since", (self.now - timedelta(minutes=1)).isoformat(),
                                      "--root", str(self.root)]), 3)

    def test_locked_file_is_not_clean(self):
        path = str(self.write("held.bin", b"abc"))
        args = ["--since", (self.now - timedelta(minutes=1)).isoformat(), "--root", str(self.root)]
        with mock.patch.object(ns, "is_all_nul", return_value=None):
            self.assertEqual(self.run_scan()[2], [path])
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(ns.main(args), 3)
            self.assertIn(path, out.getvalue())   # named, so someone can close the app that holds it
        self.assertEqual(ns.main(args), 0)

    def test_hit_still_exits_2_with_a_locked_file(self):
        self.write("held.bin", b"abc")
        self.write("z.bin", b"\0" * 3)
        real = ns.is_all_nul
        with mock.patch.object(ns, "is_all_nul", side_effect=lambda p: None if p.endswith("held.bin") else real(p)):
            self.assertEqual(ns.main(["--since", (self.now - timedelta(minutes=1)).isoformat(),
                                      "--root", str(self.root)]), 2)

    def test_hit_still_exits_2_with_errors(self):
        self.write("a.bin", b"\0" * 3)
        real = os.scandir
        def fake(top):
            if top.endswith("bad"):
                raise PermissionError("denied")
            return real(top)
        (self.root / "bad").mkdir()
        with mock.patch.object(ns.os, "scandir", side_effect=fake):
            self.assertEqual(ns.main(["--since", (self.now - timedelta(minutes=1)).isoformat(),
                                      "--root", str(self.root)]), 2)


if __name__ == "__main__":
    unittest.main()
