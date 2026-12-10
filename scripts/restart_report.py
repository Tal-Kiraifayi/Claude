#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Read-only report for standards/session-restart-and-resume.md, section 5.

Lists messages between the named sessions that were never delivered, worktrees
holding uncommitted or unpushed work, and local ports nothing listens on.
Prints no message text unless --full is given.
Exit status: 0 everything asked for was checked, 3 something could not be checked.
"""
import argparse
import json
import re
import socket
import subprocess
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import NamedTuple

PARTIAL = 3
RECEIVED = re.compile(r"<cross-session-message [^>]*>\n(.*?)\n</cross-session-message>", re.DOTALL)
NOTICE = "\n\n<artifact-content-authored-by-others/>"


class Message(NamedTuple):
    time: datetime
    sender: str
    to: str
    summary: str
    text: str


class Worktree(NamedTuple):
    path: str
    branch: str
    changed: int
    unpushed: int
    touched: datetime | None  # None: cannot be told


def instant(value):
    """An aware UTC time, or None when the value is not a time."""
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (AttributeError, ValueError):
        return None
    return (parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)).astimezone(timezone.utc)


def _entries(lines):
    for line in lines:
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        if isinstance(entry, dict):
            yield entry


def _content(entry):
    message = entry.get("message")
    return message.get("content") if isinstance(message, dict) else None


def sent_messages(entry, sender):
    content = _content(entry)
    for block in content if isinstance(content, list) else []:
        if not (isinstance(block, dict) and block.get("type") == "tool_use" and block.get("name") == "SendMessage"):
            continue
        call = block.get("input")
        when = instant(entry.get("timestamp"))
        if when and isinstance(call, dict) and isinstance(call.get("message"), str) and call["message"]:
            yield Message(when, sender, str(call.get("to", "")), str(call.get("summary", "")), call["message"])


def received_texts(entry):
    """Message texts that reached a session's turn. A queued or printed message has not."""
    if entry.get("type") == "user":
        arrived = _content(entry)
    elif entry.get("type") == "attachment" and isinstance(entry.get("attachment"), dict):
        arrived = entry["attachment"].get("prompt")
    else:
        return []
    if not isinstance(arrived, str):
        return []
    return [text.split(NOTICE)[0].strip() for text in RECEIVED.findall(arrived)]


def undelivered(transcripts, since, sessions):
    """Messages to `sessions` sent since `since` that no session received, oldest first.

    `transcripts` yields (sender name, lines). The same text sent several times
    needs as many receipts; the latest sends count as the missing ones.
    """
    sent, receipts = [], Counter()
    for sender, lines in transcripts:
        for entry in _entries(lines):
            sent.extend(m for m in sent_messages(entry, sender) if m.time >= since and m.to in sessions)
            when = instant(entry.get("timestamp"))
            if when and when >= since:
                receipts.update(received_texts(entry))
    missing = []
    for message in sorted(sent):
        if receipts[message.text.strip()] > 0:
            receipts[message.text.strip()] -= 1
        else:
            missing.append(message)
    return missing


def _git(path, *args):
    """Git's output, without taking locks or starting the file-system monitor. Raises when git fails."""
    command = ["git", "--no-optional-locks", "-c", "core.fsmonitor=false", "-C", str(path), *args]
    return subprocess.run(command, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", check=True).stdout


def _changed_files(path):
    fields = iter(_git(path, "status", "--porcelain", "-z", "--untracked-files=all").split("\0"))
    for field in fields:
        if field:
            yield field[3:]
            if field[0] in "RC":
                next(fields, None)  # the old name of a rename or copy


def _last_touched(path, changed):
    head_log = Path(path, _git(path, "rev-parse", "--git-path", "logs/HEAD").strip())
    places = [head_log, *(Path(path, name) for name in changed)]
    if not all(place.is_file() for place in places):
        return None
    return datetime.fromtimestamp(max(place.stat().st_mtime for place in places), timezone.utc)


def unsaved_worktrees(repo):
    for line in _git(repo, "worktree", "list", "--porcelain").splitlines():
        if not line.startswith("worktree "):
            continue
        path = line[len("worktree "):]
        if not Path(path).is_dir():
            continue  # git lists it until it is pruned
        changed = list(_changed_files(path))
        unpushed = int(_git(path, "rev-list", "--count", "HEAD", "--not", "--remotes"))
        if changed or unpushed:
            branch = _git(path, "rev-parse", "--abbrev-ref", "HEAD").strip()
            yield Worktree(path, branch, len(changed), unpushed, _last_touched(path, changed))


def is_listening(port):
    for family, host in ((socket.AF_INET, "127.0.0.1"), (socket.AF_INET6, "::1")):
        try:
            with socket.socket(family) as probe:
                probe.settimeout(1)
                if probe.connect_ex((host, port)) == 0:
                    return True
        except OSError:
            continue
    return False


def report_messages(root, since, sessions, full):
    if not root.is_dir():
        print(f"NOT CHECKED: no transcript folder at {root}")
        return False
    complete, transcripts = True, []
    for file in root.glob("*/*.jsonl"):
        try:
            if datetime.fromtimestamp(file.stat().st_mtime, timezone.utc) >= since:
                transcripts.append((file.stem[:8], file.read_text(encoding="utf-8", errors="replace").splitlines()))
        except OSError as problem:
            complete = False
            print(f"NOT CHECKED: {file.name[:8]} ({type(problem).__name__})")
    missing = undelivered(transcripts, since, sessions)
    print(f"{len(missing)} undelivered, {len(transcripts)} transcripts read")
    for message in missing:
        print(f"- {message.time:%Y-%m-%d %H:%M} UTC, from transcript {message.sender}, to {message.to}: {message.summary}")
        if full:
            print(f"\n{message.text}\n")
    return complete


def report_worktrees(repos, since):
    complete = True
    for repo in repos:
        older = 0
        try:
            for tree in unsaved_worktrees(repo):
                if tree.touched and tree.touched < since:
                    older += 1
                    continue
                unsure = "" if tree.touched else ", last touched unknown"
                print(f"- {tree.path} [{tree.branch}]: {tree.changed} changed, {tree.unpushed} unpushed{unsure}")
            print(f"- {repo}: {older} more not touched since then")
        except (OSError, ValueError, subprocess.CalledProcessError) as problem:
            complete = False
            print(f"- {repo}: NOT CHECKED ({type(problem).__name__})")
    return complete


def _time(value):
    parsed = instant(value)
    if parsed is None:
        raise argparse.ArgumentTypeError("give a time such as 2026-01-31T08:00Z")
    return parsed


def _port(value):
    if not (value.isdigit() and 1 <= int(value) <= 65535):
        raise argparse.ArgumentTypeError("a port is 1 to 65535")
    return int(value)


def main(arguments=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--since", type=_time, default=datetime.now(timezone.utc) - timedelta(hours=24),
                        help="the last checkpoint before the interruption (default: 24 hours ago)")
    parser.add_argument("--transcripts", type=Path, default=Path.home() / ".claude" / "projects")
    parser.add_argument("--session", action="append", default=[], help="a session whose missed messages to list")
    parser.add_argument("--repo", type=Path, action="append", default=[])
    parser.add_argument("--port", type=_port, action="append", default=[])
    parser.add_argument("--full", action="store_true", help="also print the text of undelivered messages")
    options = parser.parse_args(arguments)

    print(f"Since {options.since:%Y-%m-%d %H:%M} UTC")
    print("\n## Messages")
    messages_ok = bool(options.session)
    if options.session:
        messages_ok = report_messages(options.transcripts, options.since, set(options.session), options.full)
    else:
        print("NOT CHECKED: name the sessions with --session")
    print("\n## Worktrees with unsaved work")
    worktrees_ok = report_worktrees(options.repo, options.since)
    print("\n## Local ports")
    for port in options.port:
        print(f"- {port}: {'something is listening' if is_listening(port) else 'NOTHING IS LISTENING'}")
    return 0 if messages_ok and worktrees_ok else PARTIAL


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
