#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Read-only report for standards/session-restart-and-resume.md, section 5.

Lists messages between sessions that were never delivered, worktrees holding
uncommitted or unpushed work, and local service ports that are down.
"""
import argparse
import json
import socket
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path


def _entries(lines):
    for line in lines:
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        if isinstance(entry, dict):
            yield entry


def sent_messages(entry):
    """The SendMessage calls in one transcript entry."""
    content = (entry.get("message") or {}).get("content")
    if not isinstance(content, list):
        return
    for block in content:
        if (isinstance(block, dict) and block.get("type") == "tool_use"
                and block.get("name") == "SendMessage"):
            call = block.get("input") or {}
            if call.get("message"):
                yield {"time": entry.get("timestamp", ""), "to": call.get("to", ""),
                       "summary": call.get("summary", ""), "message": call["message"]}


def is_receipt(entry):
    """True for an entry that shows a message arriving, not one waiting, sent or printed by a command."""
    if entry.get("type") not in ("user", "attachment"):
        return False
    content = (entry.get("message") or {}).get("content")
    blocks = content if isinstance(content, list) else []
    return not any(isinstance(b, dict) and b.get("type") == "tool_result" for b in blocks)


def undelivered(transcripts, since, to_prefix="local_"):
    """Messages sent since `since` whose text no session received, oldest first.

    `transcripts` is an iterable of line iterables, one per session transcript.
    """
    sent, received = [], []
    for lines in transcripts:
        for entry in _entries(lines):
            if entry.get("timestamp", "") < since:
                continue
            sent.extend(m for m in sent_messages(entry) if m["to"].startswith(to_prefix))
            if is_receipt(entry):
                received.append(json.dumps(entry, ensure_ascii=False))
    arrived = "\n".join(received)

    def has_arrived(message):
        return json.dumps(message["message"], ensure_ascii=False)[1:-1] in arrived

    missing = {(m["time"], m["to"]): m for m in sent if not has_arrived(m)}
    return [missing[key] for key in sorted(missing)]


def _git(path, *args):
    done = subprocess.run(["git", "--no-optional-locks", "-C", str(path), *args], capture_output=True,
                          text=True, encoding="utf-8", errors="replace", check=False)
    return done.stdout.rstrip("\n") if done.returncode == 0 else None


def _last_touched(path, changed_files):
    """When HEAD last moved or a changed file was last written, whichever is later."""
    head_log = Path(path, _git(path, "rev-parse", "--git-path", "logs/HEAD") or "")
    places = [head_log, *(Path(path, name) for name in changed_files)]
    return max((place.stat().st_mtime for place in places if place.is_file()), default=time.time())


def unsaved_worktrees(repo):
    """(path, branch, changed files, commits on no remote, last touched) for each worktree holding any."""
    listing = _git(repo, "worktree", "list", "--porcelain") or ""
    for line in listing.splitlines():
        if not line.startswith("worktree "):
            continue
        path = line[len("worktree "):]
        changed = [entry[3:].strip('"') for entry in (_git(path, "status", "--porcelain") or "").splitlines()]
        unpushed = int(_git(path, "rev-list", "--count", "HEAD", "--not", "--remotes") or 0)
        if changed or unpushed:
            yield (path, _git(path, "rev-parse", "--abbrev-ref", "HEAD"), len(changed), unpushed,
                   _last_touched(path, changed))


def is_listening(port):
    with socket.socket() as probe:
        probe.settimeout(1)
        return probe.connect_ex(("127.0.0.1", port)) == 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hours", type=float, default=24, help="how far back to look")
    parser.add_argument("--transcripts", type=Path, default=Path.home() / ".claude" / "projects")
    parser.add_argument("--repo", type=Path, action="append", default=[])
    parser.add_argument("--port", type=int, action="append", default=[])
    options = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    since = (datetime.now(timezone.utc) - timedelta(hours=options.hours)).strftime("%Y-%m-%dT%H:%M")
    oldest = time.time() - options.hours * 3600
    files = [f for f in options.transcripts.glob("*/*.jsonl") if f.stat().st_mtime >= oldest]
    transcripts = (f.open(encoding="utf-8", errors="replace") for f in files)

    missing = undelivered(transcripts, since)
    print(f"## Undelivered messages since {since} UTC: {len(missing)}")
    for message in missing:
        print(f"\n### {message['time'][:16]} to {message['to']}: {message['summary']}\n{message['message']}")

    print("\n## Worktrees with unsaved work")
    for repo in options.repo:
        if _git(repo, "rev-parse", "--git-dir") is None:
            print(f"- {repo}: NOT A REPOSITORY, not checked")
            continue
        older = 0
        for path, branch, changed, unpushed, touched in unsaved_worktrees(repo):
            if touched < oldest:
                older += 1
                continue
            print(f"- {path} [{branch}]: {changed} changed, {unpushed} unpushed")
        print(f"- {repo}: {older} more not touched in this window")

    print("\n## Local services")
    for port in options.port:
        print(f"- {port}: {'up' if is_listening(port) else 'DOWN'}")


if __name__ == "__main__":
    main()
