#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Read-only report for standards/session-restart-and-resume.md, section 5.

Lists messages between the named sessions that the recipient never received, worktrees
holding uncommitted or unpushed work, and local ports nothing listens on.
Prints no message text unless --full is given.
Exit status: 0 everything asked for was checked, 3 something could not be checked.
"""
import argparse
import json
import os
import re
import socket
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import NamedTuple

PARTIAL = 3
RECEIVED = re.compile(r"<cross-session-message ([^>]*)>\n(.*?)\n</cross-session-message>", re.DOTALL)
SENDER = {name: re.compile(rf'(?<!\S){name}="([^"]*)"') for name in ("from-session", "from")}
NOTICE = "\n\n<artifact-content-authored-by-others/>"


class Send(NamedTuple):
    time: datetime
    to: str
    summary: str
    text: str
    senders: set  # more than one when a forked session holds a copy of this call


class Receipt(NamedTuple):
    time: datetime
    sender: str
    body: str
    recipients: set  # more than one when a forked session holds a copy of this entry


class Missing(NamedTuple):
    send: Send
    certain: bool  # False: the same text was sent more than once and only some arrived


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
        return (parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)).astimezone(timezone.utc)
    except (AttributeError, ValueError, OverflowError):
        return None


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


def _sends(entry):
    """(call id, recipient, summary, text) of each message the entry sends."""
    content = _content(entry)
    for block in content if isinstance(content, list) else []:
        if not (isinstance(block, dict) and block.get("type") == "tool_use" and block.get("name") == "SendMessage"):
            continue
        call = block.get("input")
        if isinstance(call, dict) and isinstance(call.get("message"), str) and call["message"]:
            yield block.get("id"), str(call.get("to", "")), str(call.get("summary", "")), call["message"]


def _arrived_texts(entry):
    """The texts that reached the session's turn. Queued messages and tool output have not."""
    if entry.get("type") == "attachment" and isinstance(entry.get("attachment"), dict):
        content = entry["attachment"].get("prompt")
    else:
        content = _content(entry) if entry.get("type") == "user" else None
    blocks = content if isinstance(content, list) else [{"type": "text", "text": content}]
    return [block["text"] for block in blocks
            if isinstance(block, dict) and block.get("type") == "text" and isinstance(block.get("text"), str)]


def _receipts(entry):
    """(sender, body) of each message the entry delivers."""
    for text in _arrived_texts(entry):
        for attributes, body in RECEIVED.findall(text):
            found = SENDER["from-session"].search(attributes) or SENDER["from"].search(attributes)
            yield found.group(1) if found else "", body


def _collect(transcripts, since):
    """Sends and receipts in the window. An entry copied into a forked session is counted once."""
    sends, receipts = {}, {}
    for session, lines in transcripts:
        for number, entry in enumerate(_entries(lines)):
            when = instant(entry.get("timestamp"))
            if when is None or when < since:
                continue
            place = (session, number)
            for index, (call, to, summary, text) in enumerate(_sends(entry)):
                sends.setdefault(call or (place, index), Send(when, to, summary, text, set())).senders.add(session)
            for index, (sender, body) in enumerate(_receipts(entry)):
                key = (entry.get("uuid") or place, index)
                receipts.setdefault(key, Receipt(when, sender, body, set())).recipients.add(session)
    return sends.values(), receipts.values()


def _delivers(receipt, send):
    body, text = receipt.body.strip(), send.text.strip()
    return (send.to in receipt.recipients and receipt.sender in send.senders and receipt.time >= send.time
            and (body == text or body.startswith(text + NOTICE)))


def undelivered(transcripts, since):
    """What the sessions sent each other since `since` and the recipient did not receive, oldest first.

    `transcripts` yields (session id, lines) for every session the report covers.
    """
    transcripts = list(transcripts)
    covered = {session for session, _ in transcripts}
    sends, receipts = _collect(transcripts, since)
    waiting = sorted((send for send in sends if send.to in covered), key=lambda send: send.time)
    arrived = []
    for receipt in sorted(receipts, key=lambda receipt: receipt.time):
        match = next((send for send in waiting if _delivers(receipt, send)), None)
        if match:
            waiting.remove(match)
            arrived.append((match.to, match.text))
    return [Missing(send, (send.to, send.text) not in arrived) for send in waiting]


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
            if set(field[:2]) & set("RC"):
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


def transcript_files(root):
    """Every transcript under the root. Raises when a folder cannot be listed."""
    for project in os.scandir(root):
        if project.is_dir():
            yield from (Path(file.path) for file in os.scandir(project.path) if file.name.endswith(".jsonl"))


def report_messages(root, since, sessions, full):
    try:
        files = list(transcript_files(root))
        transcripts = []
        for session, name in sessions.items():
            [file] = [file for file in files if file.name.startswith(name)]
            with file.open(encoding="utf-8", errors="replace") as lines:
                transcripts.append((session, list(lines)))
    except OSError as problem:
        print(f"NOT CHECKED: the transcripts could not be read ({type(problem).__name__})")
        return False
    except ValueError:
        print(f"NOT CHECKED: {session} does not have exactly one transcript named {name}")
        return False
    missing = undelivered(transcripts, since)
    print(f"{len(missing)} not received, among {len(transcripts)} sessions")
    for send, certain in missing:
        unsure = "" if certain else " (UNCLEAR: the same text was sent more than once and only some arrived)"
        print(f"- {send.time:%Y-%m-%d %H:%M} UTC, {' or '.join(sorted(send.senders))} to {send.to}: {send.summary}{unsure}")
        if full:
            print(f"\n{send.text}\n")
    return True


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


def _session(value):
    session, _, transcript = value.partition("=")
    if not (session and len(transcript) >= 8):
        raise argparse.ArgumentTypeError("give <session id>=<first 8 or more characters of its transcript's file name>")
    return session, transcript


def _port(value):
    if not (value.isdigit() and 1 <= int(value) <= 65535):
        raise argparse.ArgumentTypeError("a port is 1 to 65535")
    return int(value)


def main(arguments=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--since", type=_time, default=datetime.now(timezone.utc) - timedelta(hours=24),
                        help="the last checkpoint before the interruption (default: 24 hours ago)")
    parser.add_argument("--transcripts", type=Path, default=Path.home() / ".claude" / "projects")
    parser.add_argument("--session", type=_session, action="append", default=[], metavar="ID=TRANSCRIPT",
                        help="a session to cover; messages between covered sessions are checked")
    parser.add_argument("--repo", type=Path, action="append", default=[])
    parser.add_argument("--port", type=_port, action="append", default=[])
    parser.add_argument("--full", action="store_true", help="also print the text of undelivered messages")
    options = parser.parse_args(arguments)

    print(f"Since {options.since:%Y-%m-%d %H:%M} UTC")
    print("\n## Messages")
    messages_ok = bool(options.session)
    if options.session:
        messages_ok = report_messages(options.transcripts, options.since, dict(options.session), options.full)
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
