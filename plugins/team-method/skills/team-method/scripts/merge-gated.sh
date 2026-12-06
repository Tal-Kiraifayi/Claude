#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
# Merge a pull request only when every gate holds, pinned to the head the owner approved.
# Gates, in order: the head is the approved one; every check has finished and none failed;
# no review thread is unresolved. Fails closed: if a gate cannot be read, it does not merge.
#
# Usage: merge-gated.sh <owner/repo> <pr-number> <approved-head-sha> [--check-only]
# Why: a merge printed its open-thread count and merged anyway. Displayed is not gated.
set -u

fail() { echo "NOT MERGED: $*" >&2; exit 1; }

[ $# -ge 3 ] && [ $# -le 4 ] || fail "usage: merge-gated.sh <owner/repo> <pr-number> <approved-head-sha> [--check-only]"
repo="$1"; pr="$2"; approved="$3"; mode="${4:-}"
case "$mode" in "" | --check-only) ;; *) fail "unknown option '$mode'; the only option is --check-only";; esac
[[ "$repo" =~ ^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$ ]] || fail "repository must be owner/name"
[[ "$pr" =~ ^[0-9]+$ ]] || fail "pull request number must be digits"
[[ "$approved" =~ ^[0-9a-f]{7,40}$ ]] || fail "approved head must be 7 to 40 lowercase hex characters"
owner="${repo%%/*}"; name="${repo##*/}"

head=$(gh pr view "$pr" --repo "$repo" --json headRefOid -q .headRefOid) || fail "cannot read the head"
[[ "$head" =~ ^[0-9a-f]{40}$ ]] || fail "unexpected head '$head'"
case "$head" in "$approved"*) ;; *) fail "head $head is not the approved $approved";; esac

# Wait for checks to finish (up to 10 minutes); gh exits non-zero if one fails or none are reported.
timeout 600 gh pr checks "$pr" --repo "$repo" --watch --interval 20 > /dev/null 2>&1 \
  || fail "a check failed, none were reported, or the checks did not finish in 10 minutes"
# The watch does not fail on a cancelled check: read every result. Allow pass, and skipping (a check that
# chose not to run, such as a review bot on a trivial change); refuse fail, cancel and pending.
not_passed=$(gh pr checks "$pr" --repo "$repo" --json name,bucket -q '[.[] | select(.bucket != "pass" and .bucket != "skipping") | "\(.name)=\(.bucket)"] | join(", ")') \
  || fail "cannot read check results"
[ -z "$not_passed" ] || fail "checks not passed: $not_passed"

# Read threads after the checks: a review bot opens its threads when its run finishes.
query='query($owner:String!,$name:String!,$pr:Int!){repository(owner:$owner,name:$name){pullRequest(number:$pr){reviewThreads(first:100){pageInfo{hasNextPage} nodes{isResolved}}}}}'
counts=$(gh api graphql -f query="$query" -F owner="$owner" -F name="$name" -F pr="$pr" \
  -q '.data.repository.pullRequest.reviewThreads | "\([.nodes[]|select(.isResolved|not)]|length) \(.pageInfo.hasNextPage)"') \
  || fail "cannot read review threads"
unresolved="${counts% *}"; more="${counts#* }"
[[ "$unresolved" =~ ^[0-9]+$ ]] || fail "unexpected thread count '$counts'"
[ "$more" = "false" ] || fail "more than 100 review threads; check them by hand"
[ "$unresolved" -eq 0 ] || fail "$unresolved review thread(s) unresolved"

if [ "$mode" = "--check-only" ]; then echo "ALL GATES HOLD for $repo#$pr at $head (check only, not merged)"; exit 0; fi
gh pr merge "$pr" --repo "$repo" --merge --match-head-commit "$head" || fail "merge command failed"
echo "MERGED $repo#$pr at $head"
