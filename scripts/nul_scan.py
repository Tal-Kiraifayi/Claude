"""Find files written since a time that are non-empty and entirely zero bytes.

A power loss soon after a boot can leave files that apps were writing at full
size but filled with NUL bytes (one observed case). Run this after any
restart, with the restart request time, over the profile and shared data
folders. It reads only; it never moves or deletes. Restore from the dated copy,
else from a snapshot; move caches aside rather than delete them.

Usage:
  python scripts/nul_scan.py --since 2026-12-25T16:50:00Z [--until ...] [--root DIR ...] [--json]
Exit: 0 completed, none found; 2 at least one all-NUL file; 3 not checked: the scan could not run, or a
folder or file could not be enumerated or its metadata read and nothing was found (coverage incomplete).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import dataclass
from datetime import datetime, timezone

CHUNK = 1 << 20
SHOW = 5  # unreadable paths printed
SKIP_DIRS: set[str] = set()  # quarantine folders to leave out; add with --skip


@dataclass
class Hit:
    path: str
    size: int
    written: datetime


def is_all_nul(path: str) -> bool | None:
    """True if every byte is 0, False if not, None if the file can't be read (locked)."""
    try:
        with open(path, "rb") as fh:
            while chunk := fh.read(CHUNK):
                if chunk.count(0) != len(chunk):
                    return False
        return True
    except OSError:
        return None


def scan(roots: list[str], since: datetime, until: datetime | None, skip: set[str]
         ) -> tuple[list[Hit], int, list[str], list[str]]:
    """Walk roots without following junctions or links.
    Returns hits, files checked, paths that could not be opened (locked), and paths that could not be
    enumerated or stat-ed."""
    lo, hi = since.timestamp(), (until.timestamp() if until else float("inf"))
    hits: list[Hit] = []
    checked = 0
    locked: list[str] = []
    unreadable: list[str] = []
    stack = list(roots)
    while stack:
        top = stack.pop()
        try:
            entries = list(os.scandir(top))
        except OSError:
            unreadable.append(top)
            continue
        for e in entries:
            try:
                if e.is_symlink() or e.is_junction():
                    continue
                if e.is_dir(follow_symlinks=False):
                    if e.name not in skip:
                        stack.append(e.path)
                    continue
                st = e.stat(follow_symlinks=False)
            except OSError:
                unreadable.append(e.path)
                continue
            if not (lo <= st.st_mtime <= hi) or st.st_size == 0:
                continue
            checked += 1
            verdict = is_all_nul(e.path)
            if verdict is None:
                locked.append(e.path)
            elif verdict:
                hits.append(Hit(e.path, st.st_size, datetime.fromtimestamp(st.st_mtime, timezone.utc)))
    hits.sort(key=lambda h: h.written)
    return hits, checked, locked, unreadable


def parse_time(text: str) -> datetime:
    dt = datetime.fromisoformat(text.replace("Z", "+00:00"))
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--since", required=True, help="UTC time, normally the restart request")
    ap.add_argument("--until", help="UTC time; default now")
    ap.add_argument("--root", action="append", help="folder to scan; repeatable; default the user profile")
    ap.add_argument("--skip", action="append", default=[], help="folder name to skip; repeatable")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    roots = a.root or [os.path.expanduser("~")]
    if not all(os.path.isdir(r) for r in roots):
        print(f"NOT CHECKED: a root is not a folder: {roots}")
        return 3
    try:
        since = parse_time(a.since)
        until = parse_time(a.until) if a.until else datetime.now(timezone.utc)   # "default now", captured once
    except ValueError as exc:
        print(f"NOT CHECKED: a time is not valid ({exc})")
        return 3
    hits, checked, locked, unreadable = scan(roots, since, until, SKIP_DIRS | set(a.skip))
    if a.json:
        print(json.dumps({"checked": checked, "locked": len(locked), "locked_paths": locked, "unreadable": len(unreadable),
                          "unreadable_first": unreadable[:SHOW],
                          "hits": [{"path": h.path, "size": h.size, "written": h.written.isoformat()} for h in hits]},
                         indent=2))
    else:
        print(f"{checked} files written in the window checked, {len(locked)} locked (not read), {len(hits)} all-NUL.")
        for h in hits:
            print(f"{h.written.isoformat()}  {h.size:>10}  {h.path}")
        if locked:
            print("LOCKED, so not checked:")
            for path in locked:
                print(f"  {path}")
        if unreadable:
            print(f"INCOMPLETE: {len(unreadable)} folders or files could not be listed or read; first {SHOW}:")
            for path in unreadable[:SHOW]:
                print(f"  {path}")
    if hits:
        return 2
    if unreadable or locked:
        if a.json:
            print("NOT CHECKED: coverage incomplete (see unreadable and locked_paths)", file=sys.stderr)
        else:
            print("NOT CHECKED: coverage incomplete, so no hits does not mean clean.")
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
