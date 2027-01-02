#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
# Merge a pull request only when every gate holds, pinned to the head the owner approved.
# Gates, in order: the head is the approved one; with --plan, the change is one that the plan's record allows;
# every check has finished and none failed; no review thread is unresolved.
# Fails closed: if a gate cannot be read, it does not merge.
#
# Usage: merge-gated.sh <owner/repo> <pr-number> <approved-head-sha> [--check-only]
#          [--plan <plan>@<version> [--clone <folder>]]
# --plan merges on an approval given in advance. plan_scope.py, beside this script, looks the plan up in the records,
# compares it with the owner's answer as it was captured, prints what the owner was asked, answered and shown, and
# compares every changed file with the kinds of change the record allows. Files marked JUDGE are allowed but not proved: hold them against the list (run --check-only first).
# The records are one TOML file, and the captured answers one file beside it, in one agreed repository, set below
# (records_repository, records_path, answers_path). No option and
# no variable points elsewhere. They are read from GitHub, at the commit its default branch is at, never from a file on
# this machine. Tests replace gh itself, as for every other gate, so there is no switch for a local file.
# The change is read from a local clone that holds both commits (--clone, or MERGE_GATE_CLONE). No record, another
# repository, a change outside the scope, a base that changed, a plan that ended or was withdrawn meanwhile, or anything unreadable: no merge.
# Without --plan no scope is checked: the caller says that the owner approved this pull request itself.
# --plan also records the authorization: the merge commit's body is the pull request's title, an empty line, then the
# trailers "Approved-Plan: <plan>@<version>", "Approved-Head: <full head sha>" and
# "Approved-Records: <file name>@<commit>"; the MERGED line ends with " on plan <plan>@<version>". The records'
# repository is printed here only: it may be private, and the merge commit may be public.
# If the title cannot be read, or git would not read the trailers back with that title above them, no merge.
# Why: a merge printed its open-thread count and merged anyway. Displayed is not gated. And seven changes of behaviour
# were merged on a plan for comments, tests and wording, because only the plan's name was checked (ADR 0028).
set -u

# Configuration: the agreed place of the plan records. The repository is given by the id GitHub has for it, because it
# may be private and this script is public: the id opens nothing and names nothing to who has no access.
# Another place is a change to this script, by pull request.
records_repository="R_kgDOWa_kbA"
records_path="sop/approved-plans.toml"
answers_path="sop/owner-answers.jsonl"

fail() { echo "NOT MERGED: $*" >&2; exit 1; }

usage="usage: merge-gated.sh <owner/repo> <pr-number> <approved-head-sha> [--check-only] [--plan <plan>@<version> [--clone <folder>]]"
[ $# -ge 3 ] || fail "$usage"
repo="$1"; pr="$2"; approved="$3"; shift 3
mode=""; plan=""; plan_given=0; clone="${MERGE_GATE_CLONE:-}"
while [ $# -gt 0 ]; do
  case "$1" in
    --check-only) [ -z "$mode" ] || fail "--check-only given twice"; mode="--check-only"; shift;;
    --plan)
      [ "$plan_given" -eq 0 ] || fail "--plan given twice"; plan_given=1
      [ $# -ge 2 ] || fail "invalid --plan: a value <plan>@<version> is needed"
      plan="$2"; shift 2
      [[ "$plan" =~ ^[A-Za-z0-9._/#-]{1,80}@[A-Za-z0-9._-]{1,40}$ ]] \
        || fail "invalid --plan value: it must be <plan>@<version>, plan 1-80 of letters digits . _ / # -, version 1-40 of letters digits . _ -";;
    --clone) [ $# -ge 2 ] && [ -n "$2" ] || fail "--clone needs a folder"; clone="$2"; shift 2;;
    *) fail "unknown option '$1'; $usage";;
  esac
done
[[ "$repo" =~ ^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$ ]] || fail "repository must be owner/name"
[[ "$pr" =~ ^[0-9]+$ ]] || fail "pull request number must be digits"
[[ "$approved" =~ ^[0-9a-f]{7,40}$ ]] || fail "approved head must be 7 to 40 lowercase hex characters"
owner="${repo%%/*}"; name="${repo##*/}"

head=$(gh pr view "$pr" --repo "$repo" --json headRefOid -q .headRefOid) || fail "cannot read the head"
[[ "$head" =~ ^[0-9a-f]{40}$ ]] || fail "unexpected head '$head'"
case "$head" in "$approved"*) ;; *) fail "head $head is not the approved $approved";; esac

read_base() { gh pr view "$pr" --repo "$repo" --json baseRefName,baseRefOid -q '"\(.baseRefName) \(.baseRefOid)"'; }

# Sets records_text, answers_text and records_read (file name and commit, for the merge commit), and says the full place here only.
read_records() {
  local query found place commit
  query='query($id:ID!){node(id:$id){... on Repository{nameWithOwner defaultBranchRef{target{oid}}}}}'
  found=$(gh api graphql -f query="$query" -f id="$records_repository" \
    -q '.data.node | "\(.nameWithOwner) \(.defaultBranchRef.target.oid)"') \
    && [[ "$found" =~ ^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+\ [0-9a-f]{40}$ ]] \
    || fail "cannot read the plan records: the agreed repository gives no default branch"
  place="${found% *}"; commit="${found#* }"
  records_text=$(gh api "repos/$place/contents/$records_path?ref=$commit" -H "Accept: application/vnd.github.raw") \
    || fail "cannot read the plan records $place:$records_path at $commit"
  answers_text=$(gh api "repos/$place/contents/$answers_path?ref=$commit" -H "Accept: application/vnd.github.raw") \
    || fail "cannot read the captured answers $place:$answers_path at $commit"
  echo "RECORDS $place:$records_path at $commit"
  records_read="${records_path##*/}@$commit"
}

decide_scope() {
  printf '%s\n\n%s\n' "$answers_text" "$records_text" \
    | "$python" -I "$(dirname "$0")/plan_scope.py" "$plan" "$repo" "$clone" "${base#* }" "$head"
}

# The scope of the plan comes before the wait for the checks: a change outside it is refused at once.
require_plan_scope() {
  local candidate
  [ -n "$clone" ] || fail "--plan needs a local clone with both commits: --clone or MERGE_GATE_CLONE"
  # Run each candidate: on Windows, python3 can be a stand-in that only points to the store.
  for candidate in python3 python; do
    if "$candidate" -I -c 'import tomllib' > /dev/null 2>&1; then python="$candidate"; break; fi
  done
  [ -n "$python" ] || fail "--plan needs Python 3.11 or later"
  read_records
  base=$(read_base) && [[ "$base" =~ ^[^[:space:]]+\ [0-9a-f]{40}$ ]] || fail "cannot read the base"
  decide_scope || fail "the plan $plan does not cover this pull request"
}

# The checks can take long. Right before the merge the pull request must still go to the base that was compared, and
# the plan must still allow it: it may have ended or been withdrawn, so the records are read again.
require_plan_still_holds() {
  local now
  now=$(read_base) && [ "$now" = "$base" ] || fail "the base changed from '$base' to '${now:-unreadable}' meanwhile; run the gate again"
  read_records
  decide_scope > /dev/null || fail "the plan $plan no longer covers this pull request"
}
python=""; base=""; records_text=""; answers_text=""; records_read=""
[ -z "$plan" ] || require_plan_scope

# Wait for every check to finish: up to GATE_TIMEOUT seconds (default 600), reading every GATE_INTERVAL (default 20).
# Allow pass, and skipping (a check that chose not to run, such as a review bot on a trivial change).
# Refuse at once on fail or cancel. Keep waiting while any other state is shown or no check is reported yet.
# Why a loop and not `gh pr checks --watch`: the watch returned while a check that registered late was still
# pending, so the gate refused early (2026-12-06). Done means two reads in a row, one interval apart, show the
# same checks, each passed or skipped: a check that registers late is seen before the merge.
# The deadline bounds the sleeps; each read is bounded by GATE_READ_TIMEOUT (default 60), so a stalled call
# cannot hold the gate open.
timeout_s="${GATE_TIMEOUT:-600}"; interval_s="${GATE_INTERVAL:-20}"; read_s="${GATE_READ_TIMEOUT:-60}"
[[ "$timeout_s" =~ ^[0-9]+$ && "$interval_s" =~ ^[1-9][0-9]*$ && "$read_s" =~ ^[1-9][0-9]*$ ]] \
  || fail "GATE_TIMEOUT, GATE_INTERVAL and GATE_READ_TIMEOUT must be whole seconds"
classify='(sort_by(.name) | map("\(.name)=\(.bucket)") | join(", ")) as $s
  | (if length == 0 then "NONE"
     elif any(.[]; .bucket == "fail" or .bucket == "cancel") then "FAIL"
     elif all(.[]; .bucket == "pass" or .bucket == "skipping") then "DONE"
     else "WAIT" end) + " " + $s'
deadline=$(( $(date +%s) + timeout_s )); last_done=""
while :; do
  out=$(timeout "$read_s" gh pr checks "$pr" --repo "$repo" --json name,bucket -q "$classify" 2>&1); rc=$?
  if [ $rc -eq 124 ]; then fail "cannot read check results: no answer in ${read_s}s"; fi
  if [ $rc -ne 0 ]; then
    case "$out" in *"no checks reported"*) out="NONE ";; *) fail "cannot read check results: $out";; esac
  fi
  state="${out%% *}"; seen="${out#* }"
  case "$state" in
    FAIL) fail "checks not passed: $seen";;
    DONE) [ "$seen" = "$last_done" ] && break; last_done="$seen";;
    NONE | WAIT) last_done="";;
    *) fail "unexpected check state '$out'";;
  esac
  now=$(date +%s)
  [ "$now" -lt "$deadline" ] || fail "checks did not finish in ${timeout_s}s: ${seen:-none reported}"
  wait_s=$(( deadline - now )); [ "$wait_s" -le "$interval_s" ] || wait_s="$interval_s"
  sleep "$wait_s"
done

# Read threads after the checks: a review bot opens its threads when its run finishes.
query='query($owner:String!,$name:String!,$pr:Int!){repository(owner:$owner,name:$name){pullRequest(number:$pr){reviewThreads(first:100){pageInfo{hasNextPage} nodes{isResolved}}}}}'
counts=$(gh api graphql -f query="$query" -F owner="$owner" -F name="$name" -F pr="$pr" \
  -q '.data.repository.pullRequest.reviewThreads | "\([.nodes[]|select(.isResolved|not)]|length) \(.pageInfo.hasNextPage)"') \
  || fail "cannot read review threads"
unresolved="${counts% *}"; more="${counts#* }"
[[ "$unresolved" =~ ^[0-9]+$ ]] || fail "unexpected thread count '$counts'"
[ "$more" = "false" ] || fail "more than 100 review threads; check them by hand"
[ "$unresolved" -eq 0 ] || fail "$unresolved review thread(s) unresolved"

suffix=""; [ -z "$plan" ] || suffix=" on plan $plan"
if [ "$mode" = "--check-only" ]; then
  [ -z "$plan" ] || require_plan_still_holds
  echo "ALL GATES HOLD for $repo#$pr at $head (check only, not merged)$suffix"; exit 0
fi
if [ -n "$plan" ]; then
  # The title is untrusted text: read it once, pass it only as one quoted argument, never evaluate it.
  title=$(timeout "$read_s" gh pr view "$pr" --repo "$repo" --json title -q .title) && [ -n "$title" ] || fail "cannot read the pull request title"
  require_plan_still_holds
  printf -v approval 'Approved-Plan: %s\nApproved-Head: %s\nApproved-Records: %s' "$plan" "$head" "$records_read"
  body="$title"$'\n\n'"$approval"
  # A title such as "---" or git's scissors line ends the message for git, and the trailers after it are not read.
  trailers=$(printf 'Merge pull request #%s\n\n%s\n' "$pr" "$body" | git interpret-trailers --parse) \
    || fail "cannot check the approval trailers with git"
  [ "$trailers" = "$approval" ] \
    || fail "git does not read the approval trailers under this pull request title; change the title"
  gh pr merge "$pr" --repo "$repo" --merge --match-head-commit "$head" --body "$body" || fail "merge command failed"
else
  gh pr merge "$pr" --repo "$repo" --merge --match-head-commit "$head" || fail "merge command failed"
fi
echo "MERGED $repo#$pr at $head$suffix"
