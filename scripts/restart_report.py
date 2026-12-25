#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Read-only report for standards/session-restart-and-resume.md, section 5. A helper, not proof.

Lists messages between the named sessions that the recipient never received, worktrees
holding uncommitted or unpushed work, and local ports nothing listens on.
Never prints a message's text or summary: it names the transcript line that holds the message.
Exit status: 0 everything asked for was checked, 3 something could not be checked or is unclear.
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
NOTICE = "\n\n<artifact-content-authored-by-others/>"  # the app may add this and a fixed text after a message
NAME = re.compile(r"[\w-]+")


class Send(NamedTuple):
    time: datetime
    to: str
    text: str
    place: tuple  # (session id, line number) of the first copy found
    senders: set  # more than one when a forked session holds a copy of this call


class Receipt(NamedTuple):
    time: datetime
    sender: str
    body: str
    recipients: set  # more than one when a forked session holds a copy of this entry


class Missing(NamedTuple):
    send: Send
    certain: bool  # False: a message that arrived could have been this one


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
    """(line number, entry) of each line that can be read."""
    for number, line in enumerate(lines, 1):
        try:
            entry = json.loads(line)
        except (ValueError, RecursionError):
            continue
        if isinstance(entry, dict):
            yield number, entry


def _damaged_records(lines):
    """Line numbers of the records that cannot be read, or that send a message at no known time."""
    entries = dict(_entries(lines))
    unread = [number for number, line in enumerate(lines, 1) if line.strip() and number not in entries]
    undated = [number for number, entry in entries.items()
               if instant(entry.get("timestamp")) is None and any(_sends(entry))]
    return sorted(unread + undated)


def _content(entry):
    message = entry.get("message")
    return message.get("content") if isinstance(message, dict) else None


def _id(value):
    return value if isinstance(value, str) and value else None


def _sends(entry):
    """(call id, recipient, text) of each message the entry sends."""
    content = _content(entry) if entry.get("type") == "assistant" else None  # other types hold the app's own copies
    for block in content if isinstance(content, list) else []:
        if not (isinstance(block, dict) and block.get("type") == "tool_use" and block.get("name") == "SendMessage"):
            continue
        call = block.get("input")
        if isinstance(call, dict) and isinstance(call.get("message"), str) and call["message"]:
            yield _id(block.get("id")), str(call.get("to", "")), call["message"]


def _receipts(entry):
    """(sender, body) of each message the app recorded as delivered with this entry.

    Read from the app's own `origin` record, never from the text of the turn, which can quote anything.
    """
    holder = entry.get("attachment") if entry.get("type") == "attachment" else entry
    origin = holder.get("origin") if isinstance(holder, dict) and entry.get("type") in ("user", "attachment") else None
    if not (isinstance(origin, dict) and origin.get("kind") == "peer"):
        return
    members = origin.get("members")
    for member in members if isinstance(members, list) else [origin]:  # several messages can arrive as one turn
        if isinstance(member, dict) and isinstance(member.get("body"), str):
            source = {**origin, **member}
            yield _id(source.get("fromSession")) or _id(source.get("from")), member["body"]


def _collect(transcripts, since):
    """Sends and receipts in the window. An entry copied into a forked session is counted once."""
    sends, receipts = {}, {}
    for session, lines in transcripts:
        for number, entry in _entries(lines):
            when = instant(entry.get("timestamp"))
            if when is None or when < since:
                continue
            place = _id(entry.get("uuid")) or (session, number)
            for index, (call, to, text) in enumerate(_sends(entry)):
                key = (call or (place, index), to, text)
                sends.setdefault(key, Send(when, to, text, (session, number), set())).senders.add(session)
            for index, (sender, body) in enumerate(_receipts(entry)):
                key = (place, index, sender, body)
                receipts.setdefault(key, Receipt(when, sender, body, set())).recipients.add(session)
    return sends.values(), receipts.values()


def _plain(text):
    """The text without surrounding blanks, and with the @ that the app can replace on delivery put back."""
    return text.replace("\uff20", "@").strip()


def _fits(receipt, send):
    """Whether the receipt could be for this send."""
    whole, before_notice = _plain(receipt.body), _plain(receipt.body.rpartition(NOTICE)[0])
    return (send.to in receipt.recipients and receipt.sender in send.senders and receipt.time >= send.time
            and _plain(send.text) in (whole, before_notice))


def undelivered(transcripts, since):
    """What the sessions sent each other since `since` and the recipient did not receive, oldest first.

    `transcripts` yields (session id, lines) for every session the report covers.
    Each receipt accounts for one send. Any other send it could have been for stays listed, as not certain.
    """
    transcripts = list(transcripts)
    covered = {session for session, _ in transcripts}
    sends, receipts = _collect(transcripts, since)
    waiting = sorted((send for send in sends if send.to in covered), key=lambda send: send.time)
    doubtful = []
    for receipt in sorted(receipts, key=lambda receipt: receipt.time):
        candidates = [send for send in waiting if _fits(receipt, send)]
        later = [send for send in candidates if receipt.time > send.time]  # at the same instant the order is unknown
        if later:
            received = next((send for send in later if _plain(send.text) == _plain(receipt.body)), later[0])
            waiting.remove(received)
            candidates.remove(received)
        doubtful.extend(candidates)
    return [Missing(send, send not in doubtful) for send in waiting]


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


def _read_transcripts(root, sessions):
    """[(session id, lines)]. Raises ValueError unless each session has exactly one transcript of its own."""
    files, found = list(transcript_files(root)), {}
    for session, name in sessions:
        matches = [file for file in files if file.name.startswith(name)]
        if len(matches) != 1:
            raise ValueError(f"{session} has {len(matches)} matching transcripts")
        if session in found or matches[0] in found.values():
            raise ValueError(f"{session} or its transcript is named twice")
        found[session] = matches[0]
    transcripts = []
    for session, file in found.items():
        with file.open(encoding="utf-8", errors="replace") as lines:
            transcripts.append((session, list(lines)))
    return transcripts


def report_messages(root, since, sessions):
    try:
        transcripts = _read_transcripts(root, sessions)
    except OSError as problem:
        print(f"NOT CHECKED: the transcripts could not be read ({type(problem).__name__})")
        return False
    except ValueError as problem:
        print(f"NOT CHECKED: {problem}")
        return False
    missing = undelivered(transcripts, since)
    found = f"{len(missing)} found, among {len(transcripts)} sessions. There can be more"
    nothing = f"none found, among {len(transcripts)} sessions. This is not proof"
    print(f"{found if missing else nothing}. Ask each session what it is still waiting for.")
    damaged = {session: found_at for session, lines in transcripts if (found_at := _damaged_records(lines))}
    for session, found_at in damaged.items():
        print(f"NOT CHECKED: {len(found_at)} damaged record{'s' if len(found_at) > 1 else ''} in {session}, "
              f"first at line {found_at[0]}")
    for send, certain in missing:
        unsure = "" if certain else " (UNCLEAR: a message that arrived could have been this one)"
        session, line = send.place
        print(f"- {send.time:%Y-%m-%d %H:%M} UTC, {' or '.join(sorted(send.senders))} to {send.to}: "
              f"line {line} of the transcript of {session}{unsure}")
    return not damaged and all(certain for _, certain in missing)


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
    if not (NAME.fullmatch(session) and NAME.fullmatch(transcript) and len(transcript) >= 8):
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
    options = parser.parse_args(arguments)

    print(f"Since {options.since:%Y-%m-%d %H:%M} UTC")
    print("\n## Messages")
    messages_ok = bool(options.session)
    if options.session:
        messages_ok = report_messages(options.transcripts, options.since, options.session)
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
