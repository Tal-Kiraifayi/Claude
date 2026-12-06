#!/usr/bin/env bash
# Merge a pull request only when every gate holds, pinned to the head the owner approved.
# Gates, in order: the head is the approved one; every check has finished and none failed;
# no review thread is unresolved. Fails closed: if a gate cannot be read, it does not merge.
#
# Usage: merge-gated.sh <owner/repo> <pr-number> <approved-head-sha> [--check-only]
# Why: a merge printed its open-thread count and merged anyway. Displayed is not gated.
set -u

repo="${1:?owner/repo}"; pr="${2:?pr number}"; approved="${3:?approved head sha}"; mode="${4:-merge}"
owner="${repo%%/*}"; name="${repo##*/}"

fail() { echo "NOT MERGED: $*" >&2; exit 1; }

head=$(gh pr view "$pr" --repo "$repo" --json headRefOid -q .headRefOid) || fail "cannot read the head"
[ -n "$head" ] || fail "empty head"
case "$head" in "$approved"*) ;; *) fail "head $head is not the approved $approved";; esac

# Wait for checks to finish (up to 10 minutes); gh exits non-zero if one fails.
timeout 600 gh pr checks "$pr" --repo "$repo" --watch --interval 20 > /dev/null 2>&1 \
  || fail "a check failed, or the checks did not finish in 10 minutes"

# Read threads after the checks: a review bot opens its threads when its run finishes.
unresolved=$(gh api graphql -f query="query{repository(owner:\"$owner\",name:\"$name\"){pullRequest(number:$pr){reviewThreads(first:100){nodes{isResolved}}}}}" \
  -q '[.data.repository.pullRequest.reviewThreads.nodes[]|select(.isResolved|not)]|length') \
  || fail "cannot read review threads"
[ -n "$unresolved" ] || fail "empty thread count"
[ "$unresolved" -eq 0 ] || fail "$unresolved review thread(s) unresolved"

if [ "$mode" = "--check-only" ]; then echo "ALL GATES HOLD for $repo#$pr at $head (check only, not merged)"; exit 0; fi
gh pr merge "$pr" --repo "$repo" --merge --match-head-commit "$head" || fail "merge command failed"
echo "MERGED $repo#$pr at $head"
