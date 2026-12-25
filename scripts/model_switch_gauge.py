#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Read-only gauge for standards/model-upgrade.md: when should a running session move to a newer model?

Reads a Claude Code session transcript (JSONL), finds the last model reply, and reports the
model it ran on, the context it carried, how near auto-compaction is and how long the session
has been idle. Then it applies the decision table in model-upgrade.md, section 3.

A model switch makes the next request re-read the whole conversation with no cache hits
(each model has its own cache), so the cheapest moments are a small context (just after a
compaction) or a cache that has already expired (a long idle gap).

Exit status: 0 no switch is due, 2 switch now, 4 wait (the output says until when),
3 not checked (input missing or unreadable).
"""
import argparse
import json
import sys
from datetime import datetime, timezone
from typing import NamedTuple, Optional

NO_SWITCH, SWITCH_NOW, NOT_CHECKED, WAIT = 0, 2, 3, 4

SMALL_SHARE = 0.25  # at or under this share of the window, a switch re-reads little
NEAR_SHARE = 0.75  # at or over this share, auto-compaction is near: let it run, then switch
DEFAULT_TTL_MINUTES = 60  # main-conversation cache life on a subscription; 5 on an API key


class LastReply(NamedTuple):
    time: datetime
    model: str
    context_tokens: int


class Verdict(NamedTuple):
    rule: str
    exit_code: int
    text: str


def instant(text: str) -> datetime:
    value = datetime.fromisoformat(text.replace("Z", "+00:00"))
    if value.tzinfo is None:
        raise ValueError(f"time has no zone: {text}")
    return value.astimezone(timezone.utc)


def last_reply(lines) -> Optional[LastReply]:
    """The last assistant entry that carries usage. Context = all input tokens of that request.

    Raises ValueError if a line after it can't be read: that line could be a newer reply."""
    found = None
    damaged = 0  # number of the first unreadable line since the last reply found
    for number, line in enumerate(lines, 1):
        try:
            entry = json.loads(line)
        except ValueError:
            if line.strip():
                damaged = damaged or number
            continue
        if not isinstance(entry, dict) or entry.get("type") != "assistant" or entry.get("isSidechain"):
            continue
        message = entry.get("message")
        if not isinstance(message, dict):
            continue
        usage = message.get("usage")
        if not isinstance(usage, dict) or not entry.get("timestamp") or not message.get("model"):
            continue
        try:
            tokens = sum(int(usage.get(key) or 0) for key in
                         ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
            when = instant(entry["timestamp"])
        except (ValueError, TypeError, AttributeError, OverflowError):  # a field that is not a number or a time
            damaged = damaged or number
            continue
        if tokens == 0:  # an error or synthetic entry: it says nothing about the context
            continue
        found = LastReply(when, message["model"], tokens)
        damaged = 0
    if found and damaged:
        raise ValueError(f"line {damaged}, after the last readable reply, is damaged or half written; run it again")
    return found


def decide(reply: LastReply, newest: str, role: str, hold: bool, window: int,
           ttl_minutes: float, now: datetime) -> Verdict:
    """Decision table, model-upgrade.md section 3. First matching row wins."""
    share = reply.context_tokens / window
    idle = (now - reply.time).total_seconds() / 60
    if reply.model == newest:
        return Verdict("1 current", NO_SWITCH, f"already on {newest}")
    if role == "task":
        return Verdict("2 task session", NO_SWITCH,
                       "finish the task; the next task session starts on the newest model")
    if hold:
        return Verdict("3 hold", WAIT, "mid-task or in a maintenance window: switch at the next boundary")
    if idle >= ttl_minutes:
        return Verdict("4 cache cold", SWITCH_NOW,
                       f"idle {idle:.0f} min, past the {ttl_minutes:.0f} min cache life: "
                       "the re-read costs no more on the new model")
    if share <= SMALL_SHARE:
        return Verdict("5 small context", SWITCH_NOW,
                       f"context {share:.0%} of the window: the re-read is small")
    if share >= NEAR_SHARE:
        return Verdict("6 near compaction", WAIT,
                       f"context {share:.0%} of the window: let auto-compaction run, then switch")
    return Verdict("7 otherwise", WAIT, "wait for the next compaction, then switch")


class Parser(argparse.ArgumentParser):
    """Argument errors exit NOT_CHECKED: argparse's own status, 2, means SWITCH_NOW here."""

    def error(self, message):
        self.print_usage(sys.stderr)
        self.exit(NOT_CHECKED, f"NOT CHECKED: {message}\n")


def main(argv=None) -> int:
    parser = Parser(description=__doc__.splitlines()[0])
    parser.add_argument("--transcript", required=True, help="session transcript (.jsonl)")
    parser.add_argument("--newest", required=True, help="full ID of the newest model, e.g. claude-opus-5-6")
    parser.add_argument("--role", choices=("long-lived", "task"), default="long-lived")
    parser.add_argument("--hold", action="store_true", help="mid-task or in a maintenance window")
    parser.add_argument("--window", type=int, default=200_000, help="auto-compact window in tokens")
    parser.add_argument("--ttl-minutes", type=float, default=DEFAULT_TTL_MINUTES)
    parser.add_argument("--now", help="ISO time to judge at (tests); default now")
    args = parser.parse_args(argv)
    try:
        if args.window <= 0:
            raise ValueError("--window must be positive")
        now = instant(args.now) if args.now else datetime.now(timezone.utc)
    except ValueError as error:
        print(f"NOT CHECKED: {error}")
        return NOT_CHECKED
    try:
        with open(args.transcript, encoding="utf-8") as handle:
            reply = last_reply(handle)
    except OSError as error:
        print(f"NOT CHECKED: {args.transcript}: {error.strerror}")
        return NOT_CHECKED
    except ValueError as error:
        print(f"NOT CHECKED: {args.transcript}: {error}")
        return NOT_CHECKED
    if reply is None:
        print("NOT CHECKED: no model reply with usage in the transcript")
        return NOT_CHECKED
    if reply.context_tokens > args.window:
        print(f"NOT CHECKED: context {reply.context_tokens} is over the window {args.window}; "
              "pass the session's real auto-compact window with --window")
        return NOT_CHECKED
    verdict = decide(reply, args.newest, args.role, args.hold, args.window, args.ttl_minutes, now)
    print(f"model {reply.model}; context {reply.context_tokens} tokens "
          f"({reply.context_tokens / args.window:.0%} of {args.window}); "
          f"{max(args.window - reply.context_tokens, 0)} to auto-compaction; "
          f"last reply {reply.time:%Y-%m-%dT%H:%M:%SZ}, idle {(now - reply.time).total_seconds() / 60:.0f} min")
    print(f"rule {verdict.rule}: {verdict.text}")
    return verdict.exit_code


if __name__ == "__main__":
    sys.exit(main())
