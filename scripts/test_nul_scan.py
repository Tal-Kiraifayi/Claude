"""Tests for scripts/nul_scan.py. Expected values come from its docstring's rules, not from running it."""
import os
import pathlib
import sys
import tempfile
import unittest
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
        hits, checked, _ = self.run_scan()
        self.assertEqual([h.path for h in hits], [str(p)])
        self.assertEqual(checked, 1)

    def test_file_with_any_nonzero_byte_is_not_a_hit(self):
        self.write("b.json", b"\0" * 5000 + b"x")
        self.assertEqual(self.run_scan()[0], [])

    def test_empty_file_is_not_checked(self):
        self.write("c.lock", b"")
        hits, checked, _ = self.run_scan()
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


if __name__ == "__main__":
    unittest.main()
