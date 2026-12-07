#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
# Tests for the team-method merge gate, against a stub `gh` that replays check states read by read.
# Needs bash and jq (the stub applies the gate's own jq filters, as gh does).
#
# Usage: test-merge-gated.sh [path-to-merge-gated.sh]
# Prints one line per case and ends with "ALL PASS" or "FAILED: n"; exits non-zero on any failure.
set -u

here="$(cd "$(dirname "$0")" && pwd)"
gate="${1:-$here/../plugins/team-method/skills/team-method/scripts/merge-gated.sh}"
[ -f "$gate" ] || { echo "no gate script at $gate" >&2; exit 2; }
command -v jq > /dev/null || { echo "jq is needed" >&2; exit 2; }

work="$(mktemp -d)"; trap 'rm -rf "$work"' EXIT
head_sha="0123456789abcdef0123456789abcdef01234567"

# The stub: `pr view` gives the head, `pr checks` gives the next line of $STUB/checks (a JSON array, or
# NOCHECKS, or ERROR), the last line repeating; `api graphql` gives $STUB/threads; `pr merge` records the merge.
mkdir -p "$work/bin"
cat > "$work/bin/gh" <<'STUB'
#!/usr/bin/env bash
filter() { while [ $# -gt 0 ]; do [ "$1" = "-q" ] && { printf '%s' "$2"; return; }; shift; done; }
case "$1 $2" in
  "pr view") [ "$STUB_HEAD" = "ERROR" ] && { echo "HTTP 401: Bad credentials" >&2; exit 1; }; echo "$STUB_HEAD";;
  "pr checks")
    n=$(( $(cat "$STUB/reads" 2>/dev/null || echo 0) + 1 )); echo "$n" > "$STUB/reads"
    line=$(sed -n "${n}p" "$STUB/checks"); [ -n "$line" ] || line=$(tail -n 1 "$STUB/checks")
    case "$line" in
      NOCHECKS) echo "no checks reported on the 'topic' branch" >&2; exit 1;;
      ERROR) echo "HTTP 502: Bad Gateway" >&2; exit 1;;
      STALL) sleep 30; exit 0;;
    esac
    printf '%s' "$line" | jq -r "$(filter "$@")";;
  "api graphql") [ "$(cat "$STUB/threads")" = "ERROR" ] && { echo "HTTP 401: Bad credentials" >&2; exit 1; }
                 jq -r "$(filter "$@")" < "$STUB/threads";;
  "pr merge") echo merged > "$STUB/merged";;
  *) echo "stub gh: unexpected call: $*" >&2; exit 3;;
esac
STUB
chmod +x "$work/bin/gh"

no_threads='{"data":{"repository":{"pullRequest":{"reviewThreads":{"pageInfo":{"hasNextPage":false},"nodes":[{"isResolved":true}]}}}}}'
one_thread='{"data":{"repository":{"pullRequest":{"reviewThreads":{"pageInfo":{"hasNextPage":false},"nodes":[{"isResolved":false}]}}}}}'

failures=0
# run_case <name> <expected text> <checks lines, one per read> [threads json] [approved sha] [mode] [interval]
#          [timeout] [read timeout] [most seconds the run may take]
run_case() {
  local name="$1" expect="$2" checks="$3" threads="${4:-$no_threads}" approved="${5:-$head_sha}" mode="${6---check-only}"
  local interval="${7:-1}" timeout_s="${8:-4}" read_s="${9:-10}" most="${10:-30}"
  local dir="$work/$name"; mkdir -p "$dir"
  printf '%s\n' "$checks" > "$dir/checks"; printf '%s' "$threads" > "$dir/threads"
  local out start=$SECONDS took
  out=$(PATH="$work/bin:$PATH" STUB="$dir" STUB_HEAD="${STUB_HEAD_OVERRIDE:-$head_sha}" GATE_INTERVAL="$interval" GATE_TIMEOUT="$timeout_s" \
        GATE_READ_TIMEOUT="$read_s" bash "$gate" owner/repo 7 "$approved" $mode 2>&1)
  took=$((SECONDS - start))
  if [[ "$out" != *"$expect"* ]]; then echo "FAIL  $name: expected '$expect', got '$out'"; failures=$((failures + 1))
  elif [ "$took" -gt "$most" ]; then echo "FAIL  $name: took ${took}s, more than ${most}s"; failures=$((failures + 1))
  else echo "pass  $name"; fi
}

p='{"name":"build","bucket":"pass"}'
run_case late_check_that_fails "checks not passed: build=pass, neoforge=fail" "[$p]
[$p,{\"name\":\"neoforge\",\"bucket\":\"pending\"}]
[$p,{\"name\":\"neoforge\",\"bucket\":\"fail\"}]"
run_case late_check_that_passes "ALL GATES HOLD" "[$p]
[$p,{\"name\":\"neoforge\",\"bucket\":\"pending\"}]
[$p,{\"name\":\"neoforge\",\"bucket\":\"pass\"}]"
run_case pending_then_pass "ALL GATES HOLD" '[{"name":"build","bucket":"pending"}]
[{"name":"build","bucket":"pass"}]'
run_case fail_refused_at_once "checks not passed: build=fail" '[{"name":"build","bucket":"fail"}]'
run_case cancel_refused "checks not passed: build=cancel" '[{"name":"build","bucket":"cancel"}]'
run_case skipping_allowed "ALL GATES HOLD" "[$p,{\"name\":\"CodeRabbit\",\"bucket\":\"skipping\"}]"
run_case none_reported_then_pass "ALL GATES HOLD" "NOCHECKS
[$p]"
run_case none_reported_ever "did not finish in 3s: none reported" "NOCHECKS" "$no_threads" "$head_sha" --check-only 1 3
run_case pending_forever "did not finish in 3s: build=pending" '[{"name":"build","bucket":"pending"}]' "$no_threads" "$head_sha" --check-only 1 3
run_case unknown_state_never_passes "did not finish in 3s" '[{"name":"build","bucket":"neutral"}]' "$no_threads" "$head_sha" --check-only 1 3
run_case sleep_bounded_by_deadline "did not finish in 2s" '[{"name":"build","bucket":"pending"}]' "$no_threads" "$head_sha" --check-only 20 2 10 6
run_case stalled_read_refused "no answer in 2s" "STALL" "$no_threads" "$head_sha" --check-only 1 4 2 8
run_case read_error_refused "cannot read check results" "ERROR"
run_case open_thread_refused "1 review thread(s) unresolved" "[$p]" "$one_thread"
run_case other_head_refused "is not the approved" "[$p]" "$no_threads" "fedcba9876543210fedcba9876543210fedcba98"
run_case bad_interval_refused "must be whole seconds" "[$p]" "$no_threads" "$head_sha" --check-only 0
# A credentialed read that fails must refuse, never merge (secrets standard, section 7: fail closed).
run_case thread_read_error_refused "cannot read review threads" "[$p]" "ERROR" "$head_sha" ""
run_case thread_count_garbage_refused "cannot read review threads" "[$p]" '{"data":null}' "$head_sha" ""
STUB_HEAD_OVERRIDE=ERROR run_case head_read_error_refused "cannot read the head" "[$p]" "$no_threads" "$head_sha" ""
run_case merges_when_all_hold "MERGED owner/repo#7" "[$p]" "$no_threads" "$head_sha" ""
[ -f "$work/merges_when_all_hold/merged" ] || { echo "FAIL  merges_when_all_hold: no merge call"; failures=$((failures + 1)); }
[ ! -f "$work/late_check_that_fails/merged" ] || { echo "FAIL  late_check_that_fails: merged"; failures=$((failures + 1)); }
for c in thread_read_error_refused thread_count_garbage_refused head_read_error_refused; do
  [ ! -f "$work/$c/merged" ] || { echo "FAIL  $c: merged"; failures=$((failures + 1)); }
done

if [ "$failures" -eq 0 ]; then echo "ALL PASS"; else echo "FAILED: $failures"; exit 1; fi
