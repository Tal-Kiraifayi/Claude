#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Decide whether a change lies inside what the owner allowed in a plan. merge-gated.sh enforces the answer.

Usage: plan_scope.py <plan>@<version> <owner/repo> <clone> <base sha> <head sha> < answers and records
Input: the captured answers, an empty line, then the plan records. Answers come first, so that no line of the records
can pass as an answer.
Prints what the owner was asked and one line per changed file. Exit 0: every file is allowed. Anything else: refuse.
This script trusts the input it is given; merge-gated.sh takes it from one agreed, published place only.

The record of a plan (one TOML table per plan; an unknown field is an error):
  [plans."small-fixes@2026-12-29"]
  repository = "owner/repo"
  approved = 2026-12-29
  question = "The question on the owner's button, word for word."
  answer = "The answer the owner chose."
  answer_id = "ans-0123456789abcdef"           # the captured answer, or "not captured": such a plan merges nothing
  list = "The text of the chosen option, the kinds and paths below included (see the card)."
  kinds = ["documents", "tests", "comments"]   # that list for the machine; "behaviour" is any other change
  documents = ["docs/**/*.md"]                 # paths: * stays inside one folder, ** crosses folders,
                                               # no slash at the start or the end, no comma, semicolon or parenthesis
  tests = ["src/test/**"]                      # a kind in the list needs its paths, "behaviour" too
  owner_only = ["**/decisions", ".github"]     # never on this plan, nor anything below it, in any letter case
  ends = 2026-12-30T11:00:00-06:00             # optional, with its time zone

Where a kind is allowed, owner_only must cover the paths in OWNERS: decision records, rule files for agents, .claude and
.github. No kind's own paths may cover those in NEVER: for documents and tests also main code.

The card, so that the owner sees what is enforced and the gate can compare it:
  - the question holds "(plan <plan>@<version>)", the name of the record;
  - the option that approves starts with "Yes"; no other option and no typed answer approves, nor a yes with a note;
  - the text of that option holds, once, what the record allows, its paths in the record's order:
    "Allowed in owner/repo: documents (docs/**/*.md); tests (src/test/**); comments. Only you: **/decisions, .github."
    and with an end: "Allowed in owner/repo until 2026-12-30 11:00:00-06:00: ...".

A captured answer is one JSON object in one line: id, question, options (each with label and description), answer, notes
and whatever else the capture keeps. The id is "ans-" and the first 16 hex digits of the SHA-256 of the object without
its id, as JSON in UTF-8 with sorted keys and no spaces. Question, answer and list of a plan must be its words.

Default deny: what is not proved to be a document, a test or a comment counts as behaviour.
JUDGE marks what is allowed but not proved: behaviour, every test (is it stricter?) and every new document.
"""
import ast
import datetime
import hashlib
import json
import re
import shutil
import subprocess
import sys
import textwrap
import tomllib

KINDS = ("documents", "tests", "comments", "behaviour")
PATHS_OF_KINDS = ("documents", "tests", "behaviour")
PATH_FIELDS = (*PATHS_OF_KINDS, "owner_only")
TEXT_FIELDS = ("repository", "question", "answer", "answer_id", "list")
FIELDS = {"approved", "kinds", "ends", *TEXT_FIELDS, *PATH_FIELDS}
NOT_CAPTURED = "not captured"
ROOT_OWNERS = ("decisions/0001-first.md", "CLAUDE.md", "AGENTS.md", ".claude/settings.json", ".github/workflows/build.yml")
OWNERS = (*ROOT_OWNERS, "docs/decisions/0001-first.md", "docs/CLAUDE.md", "docs/AGENTS.md")
MAIN_CODE_SAMPLES = ("src/main/java/app/Main.java", "core/src/main/java/app/Main.java", "src/app.py", "app/main.py",
                     "scripts/release.py", "build.gradle")
NEVER = {"documents": (*MAIN_CODE_SAMPLES, *ROOT_OWNERS), "tests": (*MAIN_CODE_SAMPLES, *ROOT_OWNERS), "behaviour": ROOT_OWNERS}
CARD_SEPARATORS = re.compile(r"[,;()]")
ON_THE_CARD = re.compile(r"Allowed in (\S+?)(?: until ([^;()]+?))?: (.*?)\. Only you: (.+?)\.(?=\s|$)", re.DOTALL)
MAIN_CODE = re.compile(r"(?:^|/)src/main/")
REGULAR_FILES = ("100644", "100755")


class Refused(Exception):
    """The question cannot be answered, so the answer is no."""


class CannotTell(Exception):
    """A file's comments cannot be told from its code."""


# --- The record: what the owner allowed ---

def read_input(stream):
    answers, empty_line, records = stream.read().partition(b"\n\n")
    if not empty_line:
        raise Refused("the captured answers or the plan records are missing")
    return answers, records


def read_plan(records, name, repository, now):
    try:
        plans = tomllib.loads(records.decode("utf-8")).get("plans", {})
    except ValueError as error:
        raise Refused(f"the plan records are not TOML: {error}") from error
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
    for field in TEXT_FIELDS:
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
        for pattern in plan.get(field, []):
            if pattern != pattern.strip("/"):
                return f'{field}: write "{pattern.strip("/")}", without a slash at the start or the end'
            if CARD_SEPARATORS.search(pattern):
                return f"{field}: a path can't hold a comma, a semicolon or a parenthesis, as in '{pattern}'"
    for kind in PATHS_OF_KINDS:
        if kind in plan["kinds"] and not plan.get(kind):
            return f"the kind {kind} needs its list of paths"
    return opened_too_far(plan)


def opened_too_far(plan):
    """What a record opens that no record may open, or None."""
    for sample in OWNERS:
        if plan["kinds"] and not is_owner_only(sample, plan.get("owner_only", [])):
            return f"owner_only must cover {sample}"
    for kind, samples in NEVER.items():
        for sample in samples:
            if matches(sample, plan.get(kind, [])):
                return f"{kind} must not cover {sample}"
    return None


def is_texts(value):
    return isinstance(value, list) and all(isinstance(item, str) and item for item in value)


# --- The captured answer: what the owner was asked and chose ---

def require_captured_yes(plan, name, answers):
    """Refuses a plan that is not, word for word, what the owner said yes to on the card of this plan."""
    captured = captured_answer(answers, plan["answer_id"])
    for field in ("question", "answer"):
        if plan[field] != captured[field]:
            raise Refused(f"the {field} is not the captured one")
    chosen = [option for option in captured["options"] if option["label"] == captured["answer"]]
    if len(chosen) != 1:
        raise Refused("the captured answer is none of the options of its button, so the owner chose no list")
    if not re.match(r"Yes\b", captured["answer"]):
        raise Refused(f"the captured answer doesn't approve: it is '{captured['answer']}'")
    if plan["list"] != chosen[0]["description"]:
        raise Refused("the list is not the captured one")
    if captured["notes"]:
        raise Refused("the owner added words: ask again with them in the card")
    if f"(plan {name})" not in plan["question"]:
        raise Refused(f"the card is not for the plan '{name}': its question doesn't name it")
    if plan["list"].count("Allowed in ") != 1 or allowed_on_card(plan["list"]) != allowed_by(plan):
        raise Refused(f"the kinds and paths are not those on the card: the record allows {allowed_by(plan)}")


def allowed_by(plan):
    """(repository, end, kinds with their paths, the owner's paths) of a record."""
    kinds = [(kind, plan[kind] if kind in PATHS_OF_KINDS else []) for kind in plan["kinds"]]
    return plan["repository"], str(plan.get("ends", "")), kinds, plan.get("owner_only", [])


def allowed_on_card(text):
    """The same as the card shows it, or None when it can't be read."""
    shown = ON_THE_CARD.search(text)
    if not shown:
        return None
    repository, end, kinds, owners = shown.groups()
    parts = [re.fullmatch(r"(\w+)(?: \((.+)\))?", part) for part in kinds.split("; ")] if kinds else []
    if None in parts:
        return None
    return repository, end or "", [(part[1], part[2].split(", ") if part[2] else []) for part in parts], owners.split(", ")


def captured_answer(answers, answer_id):
    if answer_id == NOT_CAPTURED:
        raise Refused("the owner's answer was not captured; ask the owner to confirm the plan on a button")
    try:
        saved = [json.loads(line) for line in answers.splitlines()]
        found = [answer for answer in saved if answer["id"] == answer_id]
    except (ValueError, TypeError, KeyError) as error:
        raise Refused(f"the captured answers cannot be read: {type(error).__name__}") from error
    if not found:
        raise Refused(f"there is no captured answer '{answer_id}'")
    if any(id_of(answer) != answer_id for answer in found):
        raise Refused(f"the captured answer '{answer_id}' was changed after it was saved")
    return found[0]


def id_of(answer):
    rest = {key: value for key, value in answer.items() if key != "id"}
    text = json.dumps(rest, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return "ans-" + hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


# --- The change: what the pull request does ---

def git(clone, *arguments):
    done = subprocess.run(["git", "--no-replace-objects", "-C", clone, *arguments], capture_output=True)
    if done.returncode:
        reason = done.stderr.decode("utf-8", "replace").strip() or "git gave no reason"
        raise Refused(f"cannot read the change in the clone (is it fetched?): {reason}")
    return done.stdout


def merged_tree(clone, base, head):
    """The files as the merge will leave them. Only these count: the base may have moved a file since the branch left."""
    if len(git(clone, "merge-base", "--all", base, head).split()) != 1:
        raise Refused("cannot read the change: the branch left its base at more than one commit")
    done = subprocess.run(["git", "--no-replace-objects", "-C", clone, "-c", "merge.renames=true",
                           "-c", "merge.directoryRenames=conflict", "merge-tree", "--write-tree", "--no-messages",
                           base, head], capture_output=True)
    if done.returncode == 1:
        raise Refused("the pull request conflicts with its base")
    if done.returncode:
        raise Refused(f"cannot read the change (git 2.38 or later is needed): {done.stderr.decode('utf-8', 'replace').strip()}")
    return done.stdout.decode().strip()


def changed_files(clone, base, head):
    """A list of (path, status, old mode, new mode, old blob, new blob), one per file that the merge changes in the base."""
    fields = git(clone, "diff", "--raw", "-z", "--no-renames", "--no-relative", "--no-abbrev", "--ignore-submodules=none",
                 base, merged_tree(clone, base, head)).split(b"\0")[:-1]
    if not fields:
        raise Refused("the pull request changes no file")
    files = []
    for entry, path in zip(fields[::2], fields[1::2], strict=True):
        old_mode, new_mode, old_blob, new_blob, status = entry.decode().lstrip(":").split(" ")
        files.append((path.decode("utf-8", "surrogateescape"), status, old_mode, new_mode, old_blob, new_blob))
    return files


def kind_of(plan, clone, path, status, old_mode, new_mode, old_blob, new_blob):
    """The kind of one file's change, and why when it counts as behaviour."""
    if status not in ("A", "M"):
        return "behaviour", "the file is removed or changes its type"
    if new_mode not in REGULAR_FILES or (status == "M" and old_mode != new_mode):
        return "behaviour", "it is no plain file, or its mode changes"
    before = git(clone, "cat-file", "blob", old_blob) if status == "M" else b""
    after = git(clone, "cat-file", "blob", new_blob)
    if b"\0" in before + after:
        return "behaviour", "a binary file"
    if not after.strip():
        return "behaviour", "the file is emptied"
    for kind in ("documents", "tests"):
        if matches(path, plan.get(kind, [])) and not MAIN_CODE.search(path):
            return kind, ""
    if status == "A":
        return "behaviour", "a new file"
    language = path.rpartition(".")[2]
    if language not in CODE_OF:
        return "behaviour", "its comments cannot be told from its code"
    try:
        same = CODE_OF[language](before) == CODE_OF[language](after)
    except (CannotTell, SyntaxError, ValueError, RecursionError, MemoryError) as error:
        return "behaviour", f"its comments cannot be told from its code: {error}"
    return ("comments", "") if same else ("behaviour", "its code changes")


def matches(path, patterns, flags=0):
    return any(re.fullmatch(expression(pattern), path, flags | re.DOTALL) for pattern in patterns)


def is_owner_only(path, patterns):
    """True if the file, or a folder above it, is the owner's."""
    parts = path.split("/")
    return any(matches("/".join(parts[:end]), patterns, re.IGNORECASE) for end in range(1, len(parts) + 1))


def expression(pattern):
    """A path pattern as a regular expression: **/ is any folders or none, ** is anything, * stays in its folder."""
    wild = {"**/": "(?:.*/)?", "**": ".*", "*": "[^/]*"}
    return "".join(wild.get(part) or re.escape(part) for part in re.split(r"(\*\*/|\*\*|\*)", pattern))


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
    if re.search(rb"^# /// ", blob, re.MULTILINE):
        raise CannotTell("comments that tools read (PEP 723)")
    return interpreter_line(blob), ast.dump(ast.parse(blob))


def shell_code(blob):
    """Bash's own reading of the script, and its lines that are not whole-line comments: both must stay the same."""
    if b"\r" in blob:
        raise CannotTell("a carriage return, which some shells read as code and others hide")
    if re.search(rb"\$\{?0|BASH_SOURCE", blob):
        raise CannotTell("the script may read its own comments")
    bash = shutil.which("bash")
    if not bash:
        raise CannotTell("no bash to read it")
    read = subprocess.run([bash, "--norc", "--pretty-print"], input=blob, capture_output=True)
    if read.returncode or read.stderr:
        raise CannotTell("bash cannot read it")
    lines = [line for line in blob.split(b"\n") if line.strip() and not line.lstrip().startswith(b"#")]
    return interpreter_line(blob), lines, read.stdout


def interpreter_line(blob):
    return blob.split(b"\n")[0] if blob.startswith(b"#!") else b""


CODE_OF = {"java": java_code, "rs": rust_code, "py": python_code, "sh": shell_code}


# --- The decision ---

def decide(stream, name, repository, clone, base, head):
    answers, records = read_input(stream)
    plan = read_plan(records, name, repository, datetime.datetime.now(datetime.timezone.utc))
    require_captured_yes(plan, name, answers)
    print(f"PLAN {name}, approved {plan['approved']}, allows: {', '.join(plan['kinds']) or 'nothing'}")
    for field in ("question", "answer", "list"):
        print(textwrap.indent(f"{field}: {plan[field].strip()}", "  "))
    outside = 0
    for path, *change in changed_files(clone, base, head):
        kind, reason = kind_of(plan, clone, path, *change)
        if is_owner_only(path, plan.get("owner_only", [])):
            verdict, reason = "OUTSIDE", "only the owner decides on this path"
        elif kind not in plan["kinds"]:
            verdict = "OUTSIDE"
        elif kind == "behaviour" and not matches(path, plan["behaviour"]):
            verdict, reason = "OUTSIDE", f"{reason}, in a place where this plan allows none"
        elif kind in ("behaviour", "tests") or change[0] == "A":
            verdict = "JUDGE  "
        else:
            verdict = "in scope"
        outside += verdict == "OUTSIDE"
        shown = path if path.isprintable() else ascii(path)
        print(f"{verdict}  {shown}: {kind}{', ' + reason if reason else ''}")
    if outside:
        raise Refused(f"{outside} file(s) outside what the owner allowed; the owner decides")


def main(arguments):
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    if len(arguments) != 5:
        raise Refused("usage: plan_scope.py <plan>@<version> <owner/repo> <clone> <base sha> <head sha> < answers and records")
    decide(sys.stdin.buffer, *arguments)


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except Refused as refusal:
        sys.stdout.flush()
        sys.exit(f"REFUSED: {refusal}")
