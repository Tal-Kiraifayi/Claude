#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Decide whether a change lies inside what the owner allowed in a plan. merge-gated.sh enforces the answer.

Usage: plan_scope.py <records.toml> <plan>@<version> <owner/repo> <clone> <base sha> <head sha>
Prints the owner's words and one line per changed file. Exit 0: every file is in scope. Anything else: refuse.

The record of a plan (one TOML table per plan; an unknown field is an error):
  [plans."small-fixes@2026-12-29"]
  repository = "owner/repo"
  approved = 2026-12-29
  words = "The owner's exact words."
  kinds = ["documents", "tests", "comments"]   # and "behaviour": any other change
  documents = ["docs/*.md"]                    # paths; * also matches /
  tests = ["src/test/*"]
  owner_only = ["docs/decisions/*"]            # optional: never on this plan, whatever the kind
  ends = 2026-12-30T11:00:00-06:00             # optional, with its time zone

Default deny: what is not proved to be a document, a test or a comment counts as behaviour.
"""
import ast
import datetime
import fnmatch
import re
import shutil
import subprocess
import sys
import textwrap
import tomllib

KINDS = ("documents", "tests", "comments", "behaviour")
PATH_FIELDS = ("documents", "tests", "owner_only")
FIELDS = {"repository", "approved", "words", "kinds", "ends", *PATH_FIELDS}
REGULAR_FILES = ("100644", "100755")


class Refused(Exception):
    """The question cannot be answered, so the answer is no."""


class CannotTell(Exception):
    """A file's comments cannot be told from its code."""


# --- The record: what the owner allowed ---

def read_plan(records, name, repository, now):
    try:
        with open(records, "rb") as file:
            plans = tomllib.load(file).get("plans", {})
    except (OSError, ValueError) as error:
        raise Refused(f"cannot read the plan records: {error}") from error
    plan = plans.get(name) if isinstance(plans, dict) else None
    if not isinstance(plan, dict):
        raise Refused(f"there is no record of the plan '{name}'")
    problem = problem_in(plan)
    if problem:
        raise Refused(f"the record of the plan '{name}' is malformed: {problem}")
    if plan["repository"].lower() != repository.lower():
        raise Refused(f"the plan '{name}' is for {plan['repository']}, not {repository}")
    if "ends" in plan and now >= plan["ends"]:
        raise Refused(f"the plan '{name}' ended at {plan['ends']}")
    return plan


def problem_in(plan):
    """What is wrong with a record, or None."""
    unknown = sorted(set(plan) - FIELDS)
    if unknown:
        return f"unknown field {', '.join(unknown)}"
    for field in ("repository", "words"):
        if not isinstance(plan.get(field), str) or not plan[field].strip():
            return f"{field} must be a text"
    if type(plan.get("approved")) is not datetime.date:
        return "approved must be a date"
    if "ends" in plan and not (isinstance(plan["ends"], datetime.datetime) and plan["ends"].tzinfo):
        return "ends must be a date and time with its time zone"
    if not is_texts(plan.get("kinds")) or not set(plan["kinds"]) <= set(KINDS):
        return f"kinds must be a list out of {', '.join(KINDS)}"
    for field in PATH_FIELDS:
        if not is_texts(plan.get(field, [])):
            return f"{field} must be a list of paths"
    for kind in ("documents", "tests"):
        if kind in plan["kinds"] and not plan.get(kind):
            return f"the kind {kind} needs its list of paths"
    return None


def is_texts(value):
    return isinstance(value, list) and all(isinstance(item, str) and item for item in value)


# --- The change: what the pull request does ---

def git(clone, *arguments):
    done = subprocess.run(["git", "--no-replace-objects", "-C", clone, *arguments], capture_output=True)
    if done.returncode:
        reason = done.stderr.decode("utf-8", "replace").strip() or "git gave no reason"
        raise Refused(f"cannot read the change in the clone (is it fetched?): {reason}")
    return done.stdout


def changed_files(clone, base, head):
    """One (path, status, old mode, new mode, old blob, new blob) per file, from where the branch left its base."""
    forks = git(clone, "merge-base", "--all", base, head).decode().split()
    if len(forks) != 1:
        raise Refused("cannot read the change: the branch left its base at more than one commit")
    fields = git(clone, "diff", "--raw", "-z", "--no-renames", "--no-abbrev", "--ignore-submodules=none",
                 forks[0], head).split(b"\0")[:-1]
    if not fields:
        raise Refused("the pull request changes no file")
    for entry, path in zip(fields[::2], fields[1::2], strict=True):
        old_mode, new_mode, old_blob, new_blob, status = entry.decode().lstrip(":").split(" ")
        yield path.decode("utf-8", "surrogateescape"), status, old_mode, new_mode, old_blob, new_blob


def kind_of(plan, clone, path, status, old_mode, new_mode, old_blob, new_blob):
    """The kind of one file's change, and why when it counts as behaviour."""
    if status not in ("A", "M"):
        return "behaviour", "the file is removed or changes its type"
    if new_mode not in REGULAR_FILES or (status == "M" and old_mode != new_mode):
        return "behaviour", "it is no plain file, or its mode changes"
    for kind in ("documents", "tests"):
        if matches(path, plan.get(kind, [])):
            return kind, ""
    if status == "A":
        return "behaviour", "a new file"
    language = path.rpartition(".")[2]
    if language not in CODE_OF:
        return "behaviour", "its comments cannot be told from its code"
    try:
        before, after = (CODE_OF[language](git(clone, "cat-file", "blob", blob)) for blob in (old_blob, new_blob))
    except (CannotTell, SyntaxError, ValueError, RecursionError, MemoryError) as error:
        return "behaviour", f"its comments cannot be told from its code: {error}"
    return ("comments", "") if before == after else ("behaviour", "its code changes")


def matches(path, patterns):
    return any(fnmatch.fnmatchcase(path, pattern) for pattern in patterns)


# --- A file's code without its comments. Each reader raises when it is not sure. ---

JAVA = re.compile(r'''
    (?P<text>    """(?:\\.|[^\\])*?""" | "(?:\\.|[^"\\\r\n])*" | '(?:\\.|[^'\\\r\n])+' )
  | (?P<comment> //[^\r\n]* | /\*.*?\*/ )
  | (?P<space>   [ \t\f\r\n]+ )
  | (?P<broken>  ["'] | /\* )
  | (?P<code>    \w+ | . )''', re.DOTALL | re.VERBOSE)

# Documentation comments count as text: programs show them as help, and their examples run as tests.
RUST = re.compile(r'''
    (?P<text>    [bc]?r(?P<fence>\#*)".*?"(?P=fence) | [bc]?"(?:\\.|[^"\\])*" | b?'(?:\\[^\n][^'\n]*|[^'\\\n])'
               | ///(?!/)[^\n]* | //![^\n]* | /\*[*!](?!/)(?:(?!/\*|\*/).)*\*/ )
  | (?P<comment> //[^\n]* | /\*(?:(?!/\*|\*/).)*\*/ )
  | (?P<space>   [ \t\f\r\n]+ )
  | (?P<broken>  " | '(?!\w) | /\* )
  | (?P<code>    '?\w+ | . )''', re.DOTALL | re.VERBOSE)


def without_comments(source, grammar):
    """The source with each run of spaces and comments as one space; text in quotes stays as it is."""
    parts = []
    for token in grammar.finditer(source):
        if token["broken"]:
            raise CannotTell(f"unfinished or nested {token['broken']}")
        if not (token["comment"] or token["space"]):
            parts.append(token.group())
        elif parts and parts[-1] != " ":
            parts.append(" ")
    return "".join(parts).strip(" ")


def java_code(blob):
    source = blob.decode("utf-8")
    # Java reads \u000a as a line end even inside a comment, so an escaped ASCII character can hide code.
    if re.search(r"\\u+00[0-7]", source):
        raise CannotTell("an escaped ASCII character")
    return without_comments(source, JAVA)


def rust_code(blob):
    return without_comments(blob.decode("utf-8"), RUST)


def python_code(blob):
    return interpreter_line(blob), ast.dump(ast.parse(blob))


def shell_code(blob):
    """Bash's own reading of the script, and its lines that are not whole-line comments: both must stay the same."""
    bash = shutil.which("bash")
    if not bash:
        raise CannotTell("no bash to read it")
    read = subprocess.run([bash, "--norc", "--pretty-print"], input=blob, capture_output=True)
    if read.returncode or read.stderr:
        raise CannotTell("bash cannot read it")
    lines = [line for line in blob.splitlines() if line.strip() and not line.lstrip().startswith(b"#")]
    return interpreter_line(blob), lines, read.stdout


def interpreter_line(blob):
    return blob.splitlines()[0] if blob.startswith(b"#!") else b""


CODE_OF = {"java": java_code, "rs": rust_code, "py": python_code, "sh": shell_code}


# --- The decision ---

def decide(records, name, repository, clone, base, head):
    plan = read_plan(records, name, repository, datetime.datetime.now(datetime.timezone.utc))
    print(f"PLAN {name}, approved {plan['approved']}, allows: {', '.join(plan['kinds']) or 'nothing'}. The owner's words:")
    print(textwrap.indent(plan["words"].strip(), "  "))
    outside = 0
    for path, *change in changed_files(clone, base, head):
        kind, reason = kind_of(plan, clone, path, *change)
        if matches(path, plan.get("owner_only", [])):
            verdict, reason = "OUTSIDE", "only the owner decides on this path"
        elif kind not in plan["kinds"]:
            verdict = "OUTSIDE"
        else:
            verdict = "JUDGE  " if kind == "behaviour" else "in scope"
        outside += verdict == "OUTSIDE"
        shown = path if path.isprintable() else ascii(path)
        print(f"{verdict}  {shown}: {kind}{', ' + reason if reason else ''}")
    if outside:
        raise Refused(f"{outside} file(s) outside what the owner allowed; the owner decides")


def main(arguments):
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    if len(arguments) != 6:
        raise Refused("usage: plan_scope.py <records.toml> <plan>@<version> <owner/repo> <clone> <base sha> <head sha>")
    decide(*arguments)


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except Refused as refusal:
        sys.stdout.flush()
        sys.exit(f"REFUSED: {refusal}")
