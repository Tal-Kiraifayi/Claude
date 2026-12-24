#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
# Merge a pull request only when every gate holds, pinned to the head the owner approved.
# Gates, in order: the head is the approved one; every check has finished and none failed;
# no review thread is unresolved. Fails closed: if a gate cannot be read, it does not merge.
#
# Usage: merge-gated.sh <owner/repo> <pr-number> <approved-head-sha> [--check-only] [--plan <plan>@<version>]
# --plan records the authorization: the merge commit's body is the pull request's title, an empty line, then the
# trailers "Approved-Plan: <plan>@<version>" and "Approved-Head: <full head sha>"; the MERGED line ends with
# " on plan <plan>@<version>". The script does NOT check that the plan exists or was approved: it records what the
# caller names, so the caller must name the plan version the owner approved. If the title cannot be read, or git would
# not read both trailers back with that title above them, no merge.
# Why: a merge printed its open-thread count and merged anyway. Displayed is not gated.
set -u

fail() { echo "NOT MERGED: $*" >&2; exit 1; }

usage="usage: merge-gated.sh <owner/repo> <pr-number> <approved-head-sha> [--check-only] [--plan <plan>@<version>]"
[ $# -ge 3 ] || fail "$usage"
repo="$1"; pr="$2"; approved="$3"; shift 3
mode=""; plan=""; plan_given=0
while [ $# -gt 0 ]; do
  case "$1" in
    --check-only) [ -z "$mode" ] || fail "--check-only given twice"; mode="--check-only"; shift;;
    --plan)
      [ "$plan_given" -eq 0 ] || fail "--plan given twice"; plan_given=1
      [ $# -ge 2 ] || fail "invalid --plan: a value <plan>@<version> is needed"
      plan="$2"; shift 2
      [[ "$plan" =~ ^[A-Za-z0-9._/#-]{1,80}@[A-Za-z0-9._-]{1,40}$ ]] \
        || fail "invalid --plan value: it must be <plan>@<version>, plan 1-80 of letters digits . _ / # -, version 1-40 of letters digits . _ -";;
    *) fail "unknown option '$1'; the options are --check-only and --plan <plan>@<version>";;
  esac
done
[[ "$repo" =~ ^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$ ]] || fail "repository must be owner/name"
[[ "$pr" =~ ^[0-9]+$ ]] || fail "pull request number must be digits"
[[ "$approved" =~ ^[0-9a-f]{7,40}$ ]] || fail "approved head must be 7 to 40 lowercase hex characters"
owner="${repo%%/*}"; name="${repo##*/}"

head=$(gh pr view "$pr" --repo "$repo" --json headRefOid -q .headRefOid) || fail "cannot read the head"
[[ "$head" =~ ^[0-9a-f]{40}$ ]] || fail "unexpected head '$head'"
case "$head" in "$approved"*) ;; *) fail "head $head is not the approved $approved";; esac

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
if [ "$mode" = "--check-only" ]; then echo "ALL GATES HOLD for $repo#$pr at $head (check only, not merged)$suffix"; exit 0; fi
if [ -n "$plan" ]; then
  # The title is untrusted text: read it once, pass it only as one quoted argument, never evaluate it.
  title=$(timeout "$read_s" gh pr view "$pr" --repo "$repo" --json title -q .title) && [ -n "$title" ] || fail "cannot read the pull request title"
  printf -v body '%s\n\nApproved-Plan: %s\nApproved-Head: %s' "$title" "$plan" "$head"
  # A title such as "---" or git's scissors line ends the message for git, and the trailers after it are not read.
  trailers=$(printf 'Merge pull request #%s\n\n%s\n' "$pr" "$body" | git interpret-trailers --parse) \
    || fail "cannot check the approval trailers with git"
  [ "$trailers" = "Approved-Plan: $plan"$'\n'"Approved-Head: $head" ] \
    || fail "git does not read the approval trailers under this pull request title; change the title"
  gh pr merge "$pr" --repo "$repo" --merge --match-head-commit "$head" --body "$body" || fail "merge command failed"
else
  gh pr merge "$pr" --repo "$repo" --merge --match-head-commit "$head" || fail "merge command failed"
fi
echo "MERGED $repo#$pr at $head$suffix"
