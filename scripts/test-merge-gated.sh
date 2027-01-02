#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
# Tests for the team-method merge gate, against a stub `gh` that replays check states read by read.
# Needs bash, git, Python 3.11 or later, and jq (the stub applies the gate's own jq filters, as gh does).
#
# Usage: test-merge-gated.sh [path-to-merge-gated.sh]
# The sections run side by side, GATE_TEST_JOBS at a time (default 4), each on its own copy of the fixture.
# Prints one line per case and ends with "ALL PASS" or "FAILED: n"; exits non-zero on any failure.
set -u

here="$(cd "$(dirname "$0")" && pwd)"
gate="${1:-$here/../plugins/team-method/skills/team-method/scripts/merge-gated.sh}"
[ -f "$gate" ] || { echo "no gate script at $gate" >&2; exit 2; }
command -v jq > /dev/null || { echo "jq is needed" >&2; exit 2; }

work="$(mktemp -d)"; trap 'rm -rf "$work"' EXIT
work="$(cd "$work" && pwd)" # C:/... would split PATH at its colon, and the real gh would answer

# A small repository for the scope of a plan. Its base holds one file of each sort; head_sha changes one line of code.
clone="$work/clone"; records="$work/approved-plans.toml"
in_clone() { git -C "$clone" -c user.name=test -c user.email=test@example.invalid -c core.autocrlf=false "$@"; }
commit_all() { in_clone add -A && in_clone commit -q --allow-empty -m "$1" && in_clone rev-parse HEAD; }
write_base() {
  mkdir -p docs/decisions src/main src/test scripts .github
  printf 'The dog barks twice.\n' > docs/guide.md
  printf 'We chose a wolf.\n' > docs/decisions/0001-wolf.md
  printf 'on: push # every push\nrun: tags/one\n' > .github/release.yml
  printf 'def test_one():\n    assert 1 == 1\n' > scripts/test_release.py
  printf 'class GateTest {}\n' > src/test/GateTest.java
  cat > src/main/Gate.java <<'EOF'
/** A gate. */
class Gate {
    // Stands on a floor.
    static final String SITE = "http://one"; // not a comment: "//"
    static final char QUOTE = '"';
    boolean holds(int top) { return top >= 8; } /* half a block */
}
EOF
  cat > scripts/release.py <<'EOF'
#!/usr/bin/env python3
"""Release one tag."""
# Ask for the commit.
def commit(tag):
    return "commits/tags/" + tag  # by name
EOF
  cat > scripts/install.sh <<'EOF'
#!/usr/bin/env bash
# Install the build.
build() { # one build
  cat <<TEXT
# usage: install
TEXT
  awk '
  # sum
  { n += $1 }' "${1#x}"
}
echo "installed"
EOF
  printf 'PK\0\1' > docs/drawing.md
  printf '# One note.\nif true; then\n' > scripts/broken.sh
  printf '#!/bin/sh\n# One note.\nsed -n 2p "$0"\n' > scripts/reads_itself.sh
  printf '# /// script\n# dependencies = ["one"]\n# ///\nprint(1)\n' > scripts/inline.py
  cat > src/main/store.rs <<'EOF'
/// Shown as help.
fn open<'a>(name: &'a str) -> char {
    // Plain remark.
    let _raw = r#"a "quoted" // part"#;
    '"'
}
EOF
  printf '/* a /* b */ " */ fn site() -> &str { "http://one" }\n' > src/main/nested.rs
}
git init -q "$clone" && ( cd "$clone" && write_base ) || { echo "cannot make the fixture" >&2; exit 2; }
base_sha=$(commit_all base)
sed -i 's/top >= 8/top >= 4/' "$clone/src/main/Gate.java"; head_sha=$(commit_all head)
[[ "$head_sha" =~ ^[0-9a-f]{40}$ ]] || { echo "cannot make the fixture" >&2; exit 2; }

# The stub: `pr view` gives the head, `pr checks` gives the next line of $STUB/checks (a JSON array, or
# NOCHECKS, or ERROR), the last line repeating; `api graphql` gives $STUB/threads; `pr merge` records the merge and its arguments, one per line;
# `pr view --json title` gives $STUB_TITLE (or ERROR, or STALL); `pr view --json baseRefName,baseRefOid` gives $STUB_BASE
# on main, and from the second read on $STUB_BASE_LATER if set. The gate under test names the records' repository by an
# id; only for that id the stub answers owner/records, and gives $STUB_RECORDS only at the commit of its default branch.
# From the second read on it gives $STUB_RECORDS_LATER, if set, at a later commit. At both commits it gives the captured
# answers, $STUB_ANSWERS.
# With $STUB_CHECKS_AFTER (seconds since 1970) the checks are not read before that time.
STUB_RECORDS_ID=$(sed -n 's/^records_repository="\(.*\)"$/\1/p' "$gate"); export STUB_RECORDS_ID
mkdir -p "$work/bin"
cat > "$work/bin/gh" <<'STUB'
#!/usr/bin/env bash
filter() { while [ $# -gt 0 ]; do [ "$1" = "-q" ] && { printf '%s' "$2"; return; }; shift; done; }
case "$1 $2" in
  "pr view") case "$*" in *title*) [ "${STUB_TITLE-}" = "ERROR" ] && { echo "HTTP 502: Bad Gateway" >&2; exit 1; }
                                    [ "${STUB_TITLE-}" = "STALL" ] && { sleep 30; exit 0; }
                                    printf '%s\n' "${STUB_TITLE-Add a thing}"; exit 0;;
                         *baseRefName,baseRefOid*)
                           if [ -f "$STUB/base_read" ] && [ -n "${STUB_BASE_LATER-}" ]; then echo "$STUB_BASE_LATER"; else echo "main $STUB_BASE"; fi
                           touch "$STUB/base_read"; exit 0;; esac
             [ "$STUB_HEAD" = "ERROR" ] && { echo "HTTP 401: Bad credentials" >&2; exit 1; }; echo "$STUB_HEAD";;
  "pr checks")
    while [ "$(date +%s)" -lt "${STUB_CHECKS_AFTER:-0}" ]; do sleep 1; done
    n=$(( $(cat "$STUB/reads" 2>/dev/null || echo 0) + 1 )); echo "$n" > "$STUB/reads"
    line=$(sed -n "${n}p" "$STUB/checks"); [ -n "$line" ] || line=$(tail -n 1 "$STUB/checks")
    case "$line" in
      NOCHECKS) echo "no checks reported on the 'topic' branch" >&2; exit 1;;
      ERROR) echo "HTTP 502: Bad Gateway" >&2; exit 1;;
      STALL) sleep 30; exit 0;;
    esac
    printf '%s' "$line" | jq -r "$(filter "$@")";;
  "api graphql") case "$*" in *nameWithOwner*)
                   case " $* " in *" id=${STUB_RECORDS_ID:-none} "*) ;; *) echo "HTTP 404: another repository was asked for" >&2; exit 1;; esac
                   ones=1111111111111111111111111111111111111111
                   [ ! -f "$STUB/records_read" ] || [ -z "${STUB_RECORDS_LATER-}" ] || ones=2222222222222222222222222222222222222222
                   default="{\"data\":{\"node\":{\"nameWithOwner\":\"owner/records\",\"defaultBranchRef\":{\"target\":{\"oid\":\"$ones\"}}}}}"
                   printf '%s' "${STUB_RECORDS_NODE:-$default}" | jq -r "$(filter "$@")"; exit 0;; esac
                 [ "$(cat "$STUB/threads")" = "ERROR" ] && { echo "HTTP 401: Bad credentials" >&2; exit 1; }
                 jq -r "$(filter "$@")" < "$STUB/threads";;
  "api repos/owner/records/contents/sop/approved-plans.toml?ref=1111111111111111111111111111111111111111") touch "$STUB/records_read"; cat "$STUB_RECORDS";;
  "api repos/owner/records/contents/sop/approved-plans.toml?ref=2222222222222222222222222222222222222222") cat "$STUB_RECORDS_LATER";;
  "api repos/owner/records/contents/sop/owner-answers.jsonl?ref=1111111111111111111111111111111111111111" | \
  "api repos/owner/records/contents/sop/owner-answers.jsonl?ref=2222222222222222222222222222222222222222") cat "$STUB_ANSWERS";;
  "api repos/"*) echo "HTTP 404: Not Found" >&2; exit 1;;
  "pr merge") echo merged > "$STUB/merged"; shift 2; printf '%s\n' "$@" > "$STUB/merge_args";;
  *) echo "stub gh: unexpected call: $*" >&2; exit 3;;
esac
STUB
chmod +x "$work/bin/gh"
[ "$(PATH="$work/bin:$PATH" command -v gh)" = "$work/bin/gh" ] || { echo "the stub gh is not the one that would run" >&2; exit 2; }

# An answer as the capture saves it, one JSON object per line. Its id is made from the rest of it: keys sorted, no spaces,
# then the first 16 hex digits of the SHA-256. jq and sha256sum make it here, so the rule is checked by other tools.
STUB_ANSWERS="$work/owner-answers.jsonl"; export STUB_ANSWERS
save_answer() { # save_answer <question> <answer> <the chosen option's text> [notes] [label of that option]: sets answer_id
  local rest
  rest=$(jq -ncS --arg q "$1" --arg a "$2" --arg l "$3" --arg n "${4-}" --arg label "${5-$2}" \
    '{call: "made-up", question: $q, answer: $a, notes: $n, options: [{label: $label, description: $l}, {label: "Not now", description: "Each one asks."}]}' \
    | tr -d '\r')
  saved_question="$1"; saved_list="$3"
  answer_id="ans-$(printf '%s' "$rest" | sha256sum | cut -c1-16)"
  printf '%s\n' "$rest" | jq -c --arg id "$answer_id" '{id: $id} + .' | tr -d '\r' >> "$STUB_ANSWERS"
}
owner_paths='"docs/decisions/*", "decisions", "**/CLAUDE.md", "**/AGENTS.md", "**/.claude", ".github"'

only_you="Only you: docs/decisions/*, decisions, **/CLAUDE.md, **/AGENTS.md, **/.claude, .github."

no_threads='{"data":{"repository":{"pullRequest":{"reviewThreads":{"pageInfo":{"hasNextPage":false},"nodes":[{"isResolved":true}]}}}}}'
one_thread='{"data":{"repository":{"pullRequest":{"reviewThreads":{"pageInfo":{"hasNextPage":false},"nodes":[{"isResolved":false}]}}}}}'

failures=0
p='{"name":"build","bucket":"pass"}'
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

# --plan: the merge records which plan version authorized it. plan_case <name> <title> <args after the sha...>
plan_case() {
  local name="$1" title="$2"; shift 2
  local dir="$work/$name"; mkdir -p "$dir"
  printf '%s\n' "[$p]" > "$dir/checks"; printf '%s' "$no_threads" > "$dir/threads"
  plan_out=$(PATH="$work/bin:$PATH" STUB="$dir" STUB_HEAD="$head_sha" STUB_BASE="$base_sha" STUB_TITLE="$title" \
             STUB_RECORDS="$records" MERGE_GATE_CLONE="$clone" GATE_INTERVAL=1 GATE_TIMEOUT=4 \
             GATE_READ_TIMEOUT="${PLAN_READ_TIMEOUT:-10}" bash "$gate" owner/repo 7 "$head_sha" "$@" 2>&1); plan_dir="$dir"
}
check() { # check <name> <condition result 0/1>
  if [ "$2" -eq 0 ]; then echo "pass  $1"; else echo "FAIL  $1: out='$plan_out' args='$(cat "$plan_dir/merge_args" 2>/dev/null)'"; failures=$((failures + 1)); fi
}
last_line() { printf '%s' "${plan_out##*$'\n'}"; }
# The scope of a plan: the change must be one that the list on the owner's button allows.
small="small-fixes@2026-12-29"
asked="May small fixes merge by themselves? (plan $small)"
words="Changes to documents, tests and comments."
allowed="documents (docs/**/*.md); tests (src/test/**, scripts/test_*); comments"
# card <kinds and paths as the card shows them> [place and end] [the owner's paths]: saves the owner's yes to them, which small_record then uses.
card() { save_answer "$asked" "Yes, every day" "$words Allowed in ${2-owner/repo}: $1. ${3-$only_you}"; small_answer="$answer_id"; small_list="$saved_list"; }
small_record() { # small_record [line to add] [line to drop, as a sed pattern]
  sed "${2:+/$2/d}" <<EOF
[plans."$small"]
repository = "owner/repo"
approved = 2026-12-29
question = "$asked"
answer = "Yes, every day"
answer_id = "$small_answer"
list = "$small_list"
kinds = ["documents", "tests", "comments"]
documents = ["docs/**/*.md"]
tests = ["src/test/**", "scripts/test_*"]
owner_only = [$owner_paths]
EOF
  printf '%s\n' "${1-}"
}
# change <shell code run in the clone, on the base>: sets changed_sha.
# The same change twice in a row is made once.
change() { [ "$1" != "${last_change-}" ] || return 0; last_change="$1"; in_clone checkout -q --detach "$base_sha" && ( cd "$clone" && eval "$1" ) && changed_sha=$(commit_all change); }
# scope_case <name> <expected text, or PASS> <change> [gate argument...]
scope_case() {
  local name="$1" expect="$2"; change "$3" || { echo "FAIL  $name: the fixture could not be made"; failures=$((failures + 1)); return; }
  shift 3; [ $# -gt 0 ] || set -- --plan "$small"
  local dir="$work/$name"; mkdir -p "$dir"; plan_dir="$dir"
  printf '%s\n' "[$p]" > "$dir/checks"; printf '%s' "$no_threads" > "$dir/threads"
  plan_out=$(PATH="${SCOPE_PATH:-}$work/bin:$PATH" STUB="$dir" STUB_HEAD="$changed_sha" STUB_BASE="${SCOPE_BASE:-$base_sha}" \
             STUB_RECORDS="${SCOPE_RECORDS-$records}" MERGE_GATE_RECORDS=stranger/records:plans.toml MERGE_GATE_CLONE="${SCOPE_CLONE-$clone}" GATE_INTERVAL=1 GATE_TIMEOUT=20 \
             bash "$gate" owner/repo 7 "$changed_sha" "$@" 2>&1)
  if [ "$expect" = PASS ]; then
    [[ "$(last_line)" == "MERGED owner/repo#7"* && "$plan_out" == *"Changes to documents, tests and comments."* ]]
  else # refused before any check is read, and never merged
    [[ "$plan_out" == *"$expect"* && "$(last_line)" == "NOT MERGED: "* && ! -f "$dir/merged" && ! -f "$dir/reads" ]]
  fi
  check "$name" $?
}
word='sed -i s/twice/once/ docs/guide.md'
judged() { [[ "$plan_out" == *"JUDGE    $1"* ]]; check "$2" $?; } # judged <file> <name>: the last case leaves it to a person
stricter='echo "    assert 2 == 2" >> scripts/test_release.py'

record_case() { # record_case <name> <expected text, or PASS> [line to add] [line to drop]
  small_record "${3-}" "${4-}" > "$bad_records"; SCOPE_RECORDS="$bad_records" scope_case "$1" "$2" "$word"
}

# --- The sections ---

section_checks() {
# Three and four reads, one second apart: more time than the default, so that a busy machine does not fail them.
run_case late_check_that_fails "checks not passed: build=pass, neoforge=fail" "[$p]
[$p,{\"name\":\"neoforge\",\"bucket\":\"pending\"}]
[$p,{\"name\":\"neoforge\",\"bucket\":\"fail\"}]" "" "" --check-only 1 30
run_case late_check_that_passes "ALL GATES HOLD" "[$p]
[$p,{\"name\":\"neoforge\",\"bucket\":\"pending\"}]
[$p,{\"name\":\"neoforge\",\"bucket\":\"pass\"}]" "" "" --check-only 1 30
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
}

section_plans() {
plan="release/plan-9#2"; ver="v1.2_rc-3"
longest="$(printf 'a%.0s' $(seq 1 80))@$(printf 'v%.0s' $(seq 1 40))"
for name in "$plan@$ver" "$longest"; do
  save_answer "Which? (plan $name)" "Yes" "Any fix. Allowed in owner/repo: behaviour (src/**). $only_you"
  printf '[plans."%s"]\nrepository = "owner/repo"\napproved = 2026-12-29\nquestion = "%s"\nanswer = "Yes"\nanswer_id = "%s"\nlist = "%s"\nkinds = ["behaviour"]\nbehaviour = ["src/**"]\nowner_only = [%s]\n' "$name" "$saved_question" "$answer_id" "$saved_list" "$owner_paths"
done > "$records"
plan_case plan_merge "Add a thing" --plan "$plan@$ver"
expected_args=$(printf '%s\n' 7 --repo owner/repo --merge --match-head-commit "$head_sha" --body "Add a thing

Approved-Plan: $plan@$ver
Approved-Head: $head_sha
Approved-Records: approved-plans.toml@1111111111111111111111111111111111111111")
[ "$(cat "$plan_dir/merge_args" 2>/dev/null)" = "$expected_args" ]; check plan_merge_carries_title_and_trailers $?
# The records may be private and the merge commit public: only the caller's terminal names their repository.
[[ -f "$plan_dir/merged" && "$(sed -n '8,$p' "$plan_dir/merge_args")" != *owner/records* && "$plan_out" == *"RECORDS owner/records:sop/approved-plans.toml at "* ]]; check plan_merge_message_hides_the_records_repository $?
[[ "$(last_line)" == "MERGED owner/repo#7 at $head_sha on plan $plan@$ver" ]]; check plan_merge_line $?
plan_case plan_order "Add a thing" --plan "$plan@$ver" --check-only
[[ "$(last_line)" == "ALL GATES HOLD for owner/repo#7 at $head_sha (check only, not merged) on plan $plan@$ver" && ! -f "$plan_dir/merged" ]]; check plan_check_only_no_merge $?
plan_case plan_order2 "Add a thing" --check-only --plan "$plan@$ver"
[[ "$plan_out" == *"not merged) on plan $plan@$ver" && ! -f "$plan_dir/merged" ]]; check plan_either_order $?
nasty='Fix "x" and '"'"'y'"'"' $(touch '"$work"'/pwned) `touch '"$work"'/pwned2` $HOME; rm -rf'
plan_case plan_nasty_title "$nasty" --plan "$plan@$ver"
[[ "$(sed -n 8p "$plan_dir/merge_args")" == "$nasty" && "$(sed -n 9p "$plan_dir/merge_args")" == "" && "$(sed -n 10p "$plan_dir/merge_args")" == "Approved-Plan: $plan@$ver" && ! -e "$work/pwned" && ! -e "$work/pwned2" ]]; check plan_hostile_title_unchanged_and_inert $?
plan_case no_plan_merge "Add a thing"
[[ "$(cat "$plan_dir/merge_args" 2>/dev/null)" == "$(printf '%s\n' 7 --repo owner/repo --merge --match-head-commit "$head_sha")" && "$plan_out" == "MERGED owner/repo#7 at $head_sha" ]]; check no_plan_merge_call_unchanged $?
plan_case plan_title_unreadable ERROR --plan "$plan@$ver"
[[ "$plan_out" == *"NOT MERGED: cannot read the pull request title"* && ! -f "$plan_dir/merged" ]]; check plan_unreadable_title_refused $?
plan_started=$SECONDS
PLAN_READ_TIMEOUT=3 plan_case plan_title_stalls STALL --plan "$plan@$ver"
[[ "$plan_out" == *"NOT MERGED: cannot read the pull request title"* && ! -f "$plan_dir/merged" && $((SECONDS - plan_started)) -lt 25 ]]; check plan_stalled_title_refused $?
# Git must read both trailers back from the whole message, as a merge commit carries it.
trailers() { printf 'Merge pull request #7 from owner/topic\n\n%s\n' "$(sed -n '8,$p' "$plan_dir/merge_args")" | git interpret-trailers --parse; }
both="Approved-Plan: $plan@$ver
Approved-Head: $head_sha
Approved-Records: approved-plans.toml@1111111111111111111111111111111111111111"
for title in "Add a thing" "$nasty" "Approved-Plan: other@9" "# 7 things"; do
  plan_case plan_trailers "$title" --plan "$plan@$ver"
  [[ -f "$plan_dir/merged" && "$(trailers)" == "$both" ]]; check "plan_trailers_read_back: $title" $?
done
hide_i=0
for title in "# ------------------------ >8 ------------------------" "---" "--- a thing"; do
  hide_i=$((hide_i + 1)); plan_case "plan_hides_$hide_i" "$title" --plan "$plan@$ver"
  [[ "$(last_line)" == "NOT MERGED: git does not read the approval trailers"* && ! -f "$plan_dir/merged" ]]; check "plan_title_that_hides_trailers_refused_$hide_i" $?
done
long80=$(printf 'a%.0s' $(seq 1 81)); long40=$(printf 'v%.0s' $(seq 1 41))
bad_i=0
for bad in "" "--check-only" "noversion" "@v1" "plan@" "a@b@c" "pl an@v1" "plan@v 1" "plan@v/1" 'pl$an@v1' "plan#@v+1" "$long80@v1" "plan@$long40" "plan@@v1" 'plan\n@v1' $'plan@v1\n'; do
  bad_i=$((bad_i + 1))
  plan_case "plan_bad_$bad_i" "Add a thing" --plan "$bad"
  [[ "$plan_out" == "NOT MERGED: invalid --plan"* && ! -f "$plan_dir/merged" && ! -f "$plan_dir/reads" ]]; check "plan_bad_value_$bad_i" $?
done
plan_case plan_missing_value "Add a thing" --plan
[[ "$plan_out" == "NOT MERGED: invalid --plan"* && ! -f "$plan_dir/merged" && ! -f "$plan_dir/reads" ]]; check plan_missing_value_refused $?
plan_case plan_twice "Add a thing" --plan a@1 --plan b@2
[[ "$plan_out" == "NOT MERGED: --plan given twice"* && ! -f "$plan_dir/merged" && ! -f "$plan_dir/reads" ]]; check plan_twice_refused $?
plan_case check_twice "Add a thing" --check-only --check-only
[[ "$plan_out" == "NOT MERGED: --check-only given twice"* && ! -f "$plan_dir/merged" && ! -f "$plan_dir/reads" ]]; check check_only_twice_refused $?
plan_case plan_max_ok "Add a thing" --plan "$longest" --check-only
[[ "$(last_line)" == "ALL GATES HOLD"* ]]; check plan_max_lengths_accepted $?
}

section_allows() {
# What the list allows.
scope_case scope_documents_only PASS "$word"
[[ "$plan_out" == *"in scope  docs/guide.md: documents"* ]]; check changed_document_is_in_scope $?
scope_case scope_tests_only PASS "$stricter; echo 'class DoorTest {}' > src/test/DoorTest.java"
judged scripts/test_release.py changed_test_is_left_to_a_person
judged src/test/DoorTest.java new_test_is_left_to_a_person
scope_case scope_new_document PASS "echo New. > docs/new.md"
judged docs/new.md new_document_is_left_to_a_person
scope_case scope_comments_java PASS 's="src/main/Gate.java"; sed -i "s/Stands on a floor/Needs a floor/; s/A gate\./A gate\\\\u00d7, \"open\" or not./; s/half a block/a slab/; s/^class/\/\/ One more.\nclass/" $s'
scope_case scope_comments_python PASS 'sed -i "s/# Ask.*/# Ask for its commit./; s/# by name/# by its name/" scripts/release.py'
scope_case scope_comments_shell PASS 'sed -i "s/^# Install.*/# Install one build.\n# Then stop./" scripts/install.sh'
scope_case scope_comments_rust PASS 'sed -i "s/Plain remark/Another \"remark/" src/main/store.rs'

# The seven merges of 2026-12-31 and 2027-01-01 that went beyond the words, each with its kind of change.
scope_case scope_like_536_workflow "OUTSIDE  .github/release.yml" "$word; $stricter; sed -i s/tags/refs/ .github/release.yml"
scope_case scope_like_536_script "OUTSIDE  scripts/release.py" "$word; $stricter; sed -i s,commits/tags,commits/refs/tags, scripts/release.py"
scope_case scope_like_538_condition "OUTSIDE  src/main/Gate.java" "$word; $stricter; sed -i 's/return top/return isSoft() || top/' src/main/Gate.java"
scope_case scope_like_541_new_method "OUTSIDE  src/main/Gate.java" "$word; sed -i 's/^}/    boolean isOpen() { return false; }\n}/' src/main/Gate.java"
scope_case scope_like_549_new_class "OUTSIDE  src/main/NewClass.java" "$word; echo 'class NewClass {}' > src/main/NewClass.java"
scope_case scope_like_555_number "OUTSIDE  src/main/Gate.java" "$word; $stricter; sed -i 's/>= 8/>= 7/' src/main/Gate.java"
scope_case scope_like_559_text "OUTSIDE  src/main/Gate.java" "$word; $stricter; sed -i 's,http://one,https://two,' src/main/Gate.java"
scope_case scope_like_563_shell "OUTSIDE  scripts/install.sh" "$word; $stricter; sed -i 's/^build()/COPY=\"\"\nbuild()/' scripts/install.sh"
}

section_looks_like() {
# Looks like a comment, a test or a document, and is not one.
scope_case scope_shell_line_ends "OUTSIDE  scripts/install.sh" "sed -i 's/$/\\r/' scripts/install.sh"
scope_case scope_shell_one_carriage_return "OUTSIDE  scripts/install.sh" "sed -i 's/^echo.*/&\\r/' scripts/install.sh"
scope_case scope_shell_carriage_return_in_here_document "OUTSIDE  scripts/install.sh" "sed -i 's/^# usage.*/&\\r/' scripts/install.sh"
scope_case scope_python_shebang_line_end "OUTSIDE  scripts/release.py" "sed -i '1s/$/\\r/' scripts/release.py"
scope_case scope_shell_reads_itself "OUTSIDE  scripts/reads_itself.sh" "sed -i 's/One note/Two notes/' scripts/reads_itself.sh"
scope_case scope_shell_bash_cannot_read "OUTSIDE  scripts/broken.sh" "sed -i 's/One note/Two notes/' scripts/broken.sh"
scope_case scope_python_inline_metadata "OUTSIDE  scripts/inline.py" "sed -i 's/one/two/' scripts/inline.py"
scope_case scope_test_emptied "OUTSIDE  src/test/GateTest.java: behaviour, the file is emptied" ': > src/test/GateTest.java'
scope_case scope_binary_among_tests "OUTSIDE  src/test/lib.jar: behaviour, a binary file" "printf 'PK\\0\\1' > src/test/lib.jar"
scope_case scope_binary_before "OUTSIDE  docs/drawing.md: behaviour, a binary file" 'echo "Text now." > docs/drawing.md'
scope_case scope_star_stays_in_its_folder "OUTSIDE  scripts/test_data/run.sh" 'mkdir scripts/test_data; echo "echo 1" > scripts/test_data/run.sh'
scope_case scope_java_slashes_in_text "OUTSIDE  src/main/Gate.java" 'sed -i s,//one,//two, src/main/Gate.java'
scope_case scope_java_code_commented_out "OUTSIDE  src/main/Gate.java" 'sed -i "s,^    boolean,    // boolean," src/main/Gate.java'
scope_case scope_java_escape_ends_comment "OUTSIDE  src/main/Gate.java" 'sed -i "s,// Stands.*,// Stands \\\\u000a int x;," src/main/Gate.java'
scope_case scope_java_unfinished_comment "OUTSIDE  src/main/Gate.java" 'echo "/* open" >> src/main/Gate.java'
scope_case scope_python_docstring "OUTSIDE  scripts/release.py" 'sed -i "s/Release one tag/Release a tag/" scripts/release.py'
scope_case scope_python_shebang "OUTSIDE  scripts/release.py" 'sed -i "1s/python3/python2/" scripts/release.py'
scope_case scope_python_unreadable "OUTSIDE  scripts/release.py" 'echo "def (" >> scripts/release.py'
scope_case scope_shell_here_document "OUTSIDE  scripts/install.sh" 'sed -i "s/# usage: install/# usage: remove/" scripts/install.sh'
scope_case scope_shell_awk_text "OUTSIDE  scripts/install.sh" 'sed -i "s/# sum/# total/" scripts/install.sh'
# Bash prints $"text" and "text" the same way, so its own reading is not enough.
scope_case scope_shell_translated_text "OUTSIDE  scripts/install.sh" "sed -i 's/echo \"/echo \$\"/' scripts/install.sh"
scope_case scope_shell_shebang "OUTSIDE  scripts/install.sh" 'sed -i "1s/bash/sh/" scripts/install.sh'
scope_case scope_rust_help_text "OUTSIDE  src/main/store.rs" 'sed -i "s/Shown as help/Shown/" src/main/store.rs'
scope_case scope_rust_raw_text "OUTSIDE  src/main/store.rs" 'sed -i "s,// part,// piece," src/main/store.rs'
scope_case scope_rust_nested_comment "OUTSIDE  src/main/store.rs" 'echo "/* a /* b */ fn hidden() {} */" >> src/main/store.rs'
scope_case scope_rust_text_after_nested_comment "OUTSIDE  src/main/nested.rs" 'sed -i s,//one,//two, src/main/nested.rs'
scope_case scope_other_language "OUTSIDE  .github/release.yml" 'sed -i "s/every push/each push/" .github/release.yml'
scope_case scope_test_removed "OUTSIDE  src/test/GateTest.java: behaviour, the file is removed" 'rm src/test/GateTest.java'
scope_case scope_test_moved_away "OUTSIDE  src/test/GateTest.java" 'mkdir old; mv src/test/GateTest.java old/'
# With renames followed, the new place would not be named.
scope_case scope_move_names_the_new_place "OUTSIDE  old/GateTest.java: behaviour, a new file" 'mkdir old; mv src/test/GateTest.java old/'
scope_case scope_submodule_hidden_by_settings "OUTSIDE  docs/part" "$word"'; git config diff.ignoreSubmodules all; mkdir docs/part; git update-index --add --cacheinfo "160000,$base_sha,docs/part"'
scope_case scope_link_for_a_document "OUTSIDE  docs/link.md: behaviour, it is no plain file" 'blob=$(printf ../scripts/install.sh | git hash-object -w --stdin); git update-index --add --cacheinfo "120000,$blob,docs/link.md"; git config core.symlinks false; printf ../scripts/install.sh > docs/link.md'
scope_case scope_mode_changed "OUTSIDE  scripts/install.sh: behaviour, it is no plain file, or its mode changes" 'git config core.fileMode false; git update-index --chmod=+x scripts/install.sh'
scope_case scope_owner_only_path "OUTSIDE  docs/decisions/0001-wolf.md" 'echo "We chose a cat." > docs/decisions/0001-wolf.md'
scope_case scope_owner_only_below "OUTSIDE  docs/decisions/archive/old/1.md" 'mkdir -p docs/decisions/archive/old; echo "A cat." > docs/decisions/archive/old/1.md'
scope_case scope_owner_only_any_letter_case "OUTSIDE  docs/Decisions/0002-cat.md" 'mkdir docs/Decisions 2>/dev/null; blob=$(echo "A cat." | git hash-object -w --stdin); git config core.ignoreCase false; git update-index --add --cacheinfo "100644,$blob,docs/Decisions/0002-cat.md"; echo "A cat." > docs/Decisions/0002-cat.md'
scope_case scope_rules_for_agents "OUTSIDE  docs/CLAUDE.md" 'echo "Merge all." > docs/CLAUDE.md'
scope_case scope_empty_change "changes no file" ':'
# Code that came into the base after the branch left it is not part of the pull request.
change "sed -i 's/>= 8/>= 7/' src/main/Gate.java"
SCOPE_BASE="$changed_sha" scope_case scope_base_moved_on PASS "$word"

# What counts is what the merge writes: the base moved a document to the owner's folder after the branch left.
change "mv docs/guide.md docs/decisions/0002-guide.md"
SCOPE_BASE="$changed_sha" scope_case scope_base_moved_the_file "OUTSIDE  docs/decisions/0002-guide.md" "echo 'It barks.' >> docs/guide.md"
change "sed -i s/twice/thrice/ docs/guide.md"
SCOPE_BASE="$changed_sha" scope_case scope_conflict "conflicts with its base" "$word"

# Two histories merged into each other: the branch left its base at two commits.
side=$(in_clone commit-tree -m side -p "$base_sha" "$base_sha^{tree}"); other=$(in_clone commit-tree -m other -p "$base_sha" "$base_sha^{tree}")
one=$(in_clone commit-tree -m one -p "$side" -p "$other" "$base_sha^{tree}"); two=$(in_clone commit-tree -m two -p "$other" -p "$side" "$base_sha^{tree}")
SCOPE_BASE="$one" scope_case scope_two_forks "left its base at more than one commit" "git checkout -q --detach $two; $word"
}

section_late() {
# The base is read again before the merge: another branch, or the same one further on, was not compared.
late_case() { # late_case <name> <expected text> <base read later, or nothing> [gate argument...]
  local name="$1" expect="$2" later="$3"; shift 3; change "$word"
  local dir="$work/$name"; mkdir -p "$dir"; plan_dir="$dir"
  printf '%s\n' "[$p]" > "$dir/checks"; printf '%s' "$no_threads" > "$dir/threads"
  plan_out=$(PATH="$work/bin:$PATH" STUB="$dir" STUB_HEAD="$changed_sha" STUB_BASE="$base_sha" STUB_BASE_LATER="$later" \
             STUB_RECORDS="${LATE_RECORDS:-$records}" MERGE_GATE_CLONE="$clone" GATE_INTERVAL=1 GATE_TIMEOUT=60 \
             bash "$gate" owner/repo 7 "$changed_sha" --plan "$small" "$@" 2>&1)
  [[ "$plan_out" == *"in scope  docs/guide.md"*"$expect"* && "$(last_line)" == "NOT MERGED: "* && ! -f "$dir/merged" && -f "$dir/reads" ]]
  check "$name" $?
}
late_case base_retargeted "the base changed" "release $base_sha"
late_case base_moved "the base changed" "main $head_sha"
late_case base_moved_check_only "the base changed" "main $head_sha" --check-only
late_case base_unreadable_later "the base changed" "ERROR"
# A plan that is withdrawn while the checks run; and a later record that still allows it is the one the merge names.
small_record | sed 's/^\[plans.*/[plans."other@1"]/' > "$work/withdrawn.toml"
STUB_RECORDS_LATER="$work/withdrawn.toml" late_case plan_withdrawn_meanwhile "no record of the plan" ""
STUB_RECORDS_LATER="$work/withdrawn.toml" late_case plan_withdrawn_meanwhile_check_only "no record of the plan" "" --check-only
STUB_RECORDS_LATER="$records" scope_case records_moved_on PASS "$word"
[[ "$(cat "$plan_dir/merge_args")" == *"Approved-Records: approved-plans.toml@2222222222222222222222222222222222222222" ]]; check merge_names_the_last_records $?
# A plan that ends while the checks run. The clock is the real one, so each case waits about 20 seconds.
ends_soon() {
  STUB_CHECKS_AFTER=$(( $(date +%s) + 20 )); export STUB_CHECKS_AFTER
  card "$allowed" "owner/repo until $(date -u -d "@$STUB_CHECKS_AFTER" '+%Y-%m-%d %H:%M:%S+00:00')"
  small_record "ends = $(date -u -d "@$STUB_CHECKS_AFTER" +%Y-%m-%dT%H:%M:%SZ)" > "$work/soon.toml"
}
ends_soon; LATE_RECORDS="$work/soon.toml" late_case plan_ends_meanwhile "ended at" ""
ends_soon; LATE_RECORDS="$work/soon.toml" late_case plan_ends_meanwhile_check_only "ended at" "" --check-only
unset STUB_CHECKS_AFTER
}

section_records() {
# The record. Each broken one is refused, whatever the change is.
# The gate itself names the one place of the records; neither an option nor the environment points elsewhere.
scope_case record_place_not_from_environment PASS "$word"
[[ "$plan_out" == *"RECORDS owner/records:sop/approved-plans.toml at 1111111111111111111111111111111111111111"* ]]; check record_place_and_commit_shown $?
[[ "$(cat "$plan_dir/merge_args")" != *sop/* ]]; check record_folder_stays_out_of_the_message $?
scope_case record_place_not_from_option "unknown option '--records'" "$word" --plan "$small" --records stranger/records:plans.toml
STUB_RECORDS_NODE='{"data":{"node":null}}' scope_case record_repository_unreadable "cannot read the plan records" "$word"
STUB_RECORDS_NODE='{"data":{"node":{"nameWithOwner":"owner/records","defaultBranchRef":{"target":{"oid":"main"}}}}}' \
  scope_case record_commit_unreadable "cannot read the plan records" "$word"
SCOPE_RECORDS="$work/none.toml" scope_case record_file_missing "cannot read the plan records" "$word"
scope_case record_missing "no record of the plan 'other@1'" "$word" --plan other@1
record_case record_other_repository "for owner/other, not owner/repo" 'repository = "owner/other"' '^repository'
card "$allowed" Owner/Repo
record_case record_repository_any_letter_case PASS 'repository = "Owner/Repo"' '^repository'
card "$allowed"
record_case record_not_toml "the plan records are not TOML" 'kinds = ['
record_case record_twice "the plan records are not TOML" "[plans.\"$small\"]"
record_case record_unknown_field "unknown field" 'owner_onyl = ["docs/*"]'
record_case record_unknown_kind "kinds" 'kinds = ["documents", "messages"]' '^kinds'
record_case record_without_question "question must be" "" '^question'
record_case record_without_answer "answer must be" "" '^answer ='
record_case record_without_list "list must be" "" '^list'
record_case record_empty_list "list must be" 'list = " "' '^list'
record_case record_without_date "approved" "" '^approved'
record_case record_kind_without_paths "documents" "" '^documents'
record_case record_paths_not_a_list "tests" 'tests = "src/test/*"' '^tests'
for field in documents tests owner_only; do
  for path in /docs/decisions docs/decisions/; do
    record_case "record_slash_${field}_${#path}_${path:0:1}" "$field: write \"docs/decisions\", without a slash at the start or the end" "$field = [\"$path\"]" "^$field"
  done
done
record_case record_slash_behaviour "behaviour: write \"src\"" 'behaviour = ["src/"]'
record_case record_only_a_slash "owner_only: " 'owner_only = ["/"]' '^owner_only'
card ""
record_case record_no_kind_allows_nothing "OUTSIDE  docs/guide.md" 'kinds = []' '^kinds'
card "$allowed"
record_case record_ended "ended" 'ends = 2026-12-30T11:00:00-06:00'
record_case record_end_without_zone "ends" 'ends = 2999-12-30T11:00:00'
[[ "$plan_out" == *"ends must be"* ]]; check record_end_without_zone_says_so $?
card "$allowed" "owner/repo until 2999-12-30 11:00:00-06:00"
record_case record_not_ended PASS 'ends = 2999-12-30T11:00:00-06:00'
record_case record_end_left_out "the kinds and paths are not those on the card"
card "$allowed"
}

section_answers() {
# The contract of a record: it names the answer the owner gave, and it repeats that answer's words.
record_case answer_not_named "answer_id must be" "" '^answer_id'
record_case answer_not_captured "was not captured" 'answer_id = "not captured"' '^answer_id'
record_case answer_unknown "no captured answer" 'answer_id = "ans-0000000000000000"' '^answer_id'
record_case answer_question_reworded "the question is not the captured one" 'question = "May fixes merge by themselves?"' '^question'
record_case answer_reworded "the answer is not the captured one" 'answer = "Yes"' '^answer ='
record_case answer_list_reworded "the list is not the captured one" 'list = "Changes to documents, tests, comments and code."' '^list'
save_answer "May the kennel be painted?" "Yes, in red" "One coat of paint."
record_case answer_of_another_plan "is not the captured one" "answer_id = \"$answer_id\"" '^answer_id'
# Only the chosen option counts, and only one that starts with "Yes" approves.
text="$words Allowed in owner/repo: $allowed. $only_you"
approval_case() { # approval_case <name> <expected> <answer> [label of its option]
  save_answer "$asked" "$3" "$text" "" "${4-$3}"
  record_case "$1" "$2" "answer_id = \"$answer_id\"
answer = \"$3\"" '^answer'
}
approval_case answer_typed_instead_of_chosen "none of the options" "Yes, every day" "Yes, every other day"
approval_case answer_not_now "doesn't approve" "Not yet"
approval_case answer_sounds_like_yes "doesn't approve" "Yesterday's list"
approval_case answer_yes_in_the_middle "doesn't approve" "No, not yes"
approval_case answer_plain_yes PASS "Yes"
# The card names its plan, and shows the kinds and paths that the gate enforces.
card_case() { # card_case <name> <expected> <question> <list> [line to add] [line to drop]
  save_answer "$3" "Yes, every day" "$4"
  record_case "$1" "$2" "answer_id = \"$answer_id\"
question = \"$3\"
list = \"$4\"
${5-}" "^answer_id\|^question\|^list${6:+\|$6}"
}
card_case card_without_its_plan "the card is not for the plan" "May small fixes merge by themselves?" "$text"
card_case card_of_another_plan "the card is not for the plan" "May the pond be cleaned? (plan pond@2026-12-29)" "$text"
card_case card_of_another_repository "the kinds and paths are not those on the card" "$asked" "${text/owner\/repo/owner/pond}"
card_case card_without_the_closed_list "the kinds and paths are not those on the card" "$asked" "$words"
card_case card_with_two_lists "the kinds and paths are not those on the card" "$asked" "$text Allowed in owner/repo: behaviour (src/main/**). $only_you"
not_shown="the kinds and paths are not those on the card"
record_case card_kind_added "$not_shown" 'kinds = ["documents", "tests", "comments", "behaviour"]
behaviour = ["src/main/**"]' '^kinds'
record_case card_path_added "$not_shown" 'documents = ["docs/**/*.md", "README.md"]' '^documents'
record_case card_owner_path_dropped "$not_shown" 'owner_only = ["docs/decisions", "decisions", "**/CLAUDE.md", "**/AGENTS.md", "**/.claude", ".github"]' '^owner_only'
# A path that holds the card's own separators could look like several: one text here, two paths on the card.
card "$allowed" "owner/repo" "Only you: docs/decisions/*, decisions, **/CLAUDE.md, **/AGENTS.md, **/.claude, .github, docs/release-notes, LICENSE."
record_case card_two_paths_in_one_text "owner_only: a path can't hold" "owner_only = [$owner_paths, \"docs/release-notes, LICENSE\"]" '^owner_only'
record_case card_paths_as_a_list PASS "owner_only = [$owner_paths, \"docs/release-notes\", \"LICENSE\"]" '^owner_only'
card "$allowed"
for sign in ',' ';' '(' ')'; do
  for field in documents tests owner_only behaviour; do
    record_case "path_with_${sign}_in_$field" "$field: a path can't hold" "$field = [\"docs/a${sign}b\"]" "^$field"
  done
done
# A yes with words beside it is not the yes that the card shows.
save_answer "$asked" "Yes, every day" "$text" "Not on Sundays – ever."
record_case answer_with_added_words "the owner added words: ask again with them in the card" "answer_id = \"$answer_id\"" '^answer_id'
record_case answer_with_added_words_repeated "unknown field notes" "answer_id = \"$answer_id\"
notes = \"Not on Sundays – ever.\"" '^answer_id'
# The captured answers themselves: changed after they were saved, damaged, or not there.
kept="$STUB_ANSWERS"
answers_case() { STUB_ANSWERS="$work/$1.jsonl" scope_case "$1" "$2" "$word"; }
sed 's/tests and comments/tests and code/' "$kept" > "$work/answers_edited.jsonl"
answers_case answers_edited "changed after it was saved"
{ cat "$kept"; echo '<<<<<<< ours'; } > "$work/answers_damaged.jsonl"
answers_case answers_damaged "the captured answers cannot be read"
: > "$work/answers_empty.jsonl"; answers_case answers_empty "no captured answer"
answers_case answers_not_there "cannot read the captured answers"
{ echo; cat "$kept"; } > "$work/answers_after_an_empty_line.jsonl"
answers_case answers_after_an_empty_line "NOT MERGED"
{ cat "$kept" "$kept"; } > "$work/answers_twice.jsonl"; answers_case answers_twice PASS
}

section_limits() {
# What no record may open. Where a kind is allowed, these paths stay the owner's.
record_case contract_without_owner_only "owner_only must cover" "" '^owner_only'
owner_case() { record_case "$1" "owner_only must cover $2" "owner_only = [$3]" '^owner_only'; }
owner_case contract_root_decisions decisions/0001 '"docs/decisions", "**/CLAUDE.md", "**/AGENTS.md", "**/.claude", ".github"'
owner_case contract_decisions docs/decisions/ '"decisions", "**/CLAUDE.md", "**/AGENTS.md", "**/.claude", ".github"'
owner_case contract_rules_claude CLAUDE.md '"docs/decisions", "decisions", "**/AGENTS.md", "**/.claude", ".github"'
owner_case contract_rules_agents AGENTS.md '"docs/decisions", "decisions", "**/CLAUDE.md", "**/.claude", ".github"'
owner_case contract_rules_in_folders docs/CLAUDE.md '"docs/decisions", "decisions", "decisions", "CLAUDE.md", "**/AGENTS.md", "**/.claude", ".github"'
owner_case contract_settings .claude/ '"docs/decisions", "decisions", "**/CLAUDE.md", "**/AGENTS.md", ".github"'
owner_case contract_workflows .github/ '"docs/decisions", "decisions", "**/CLAUDE.md", "**/AGENTS.md", "**/.claude"'
for field in documents tests; do
  for paths in '**' '**/*.java' 'src/**' 'core/**' '**/*.py' 'scripts/*' '.github/**' '**/*.yml' '**/*.md' 'CLAUDE.md' '.claude/**'; do
    record_case "contract_${field}_${paths//[\/*]/_}" "$field must not cover" "$field = [\"$paths\"]" "^$field"
  done
done
for paths in '**' '*' '.github/**' '**/*.yml' '**/*.md' '.claude/**' 'decisions/**'; do
  record_case "contract_behaviour_${paths//[\/*]/_}" "behaviour must not cover" "kinds = [\"behaviour\"]
behaviour = [\"$paths\"]" '^kinds'
done
# A module the samples don't name: its main code is no test, whatever the record calls it.
card "documents (docs/**/*.md); tests (plugin/**); comments"
small_record 'tests = ["plugin/**"]' '^tests' > "$bad_records"
SCOPE_RECORDS="$bad_records" scope_case contract_main_code_of_any_module "OUTSIDE  plugin/src/main/Door.java: behaviour" 'mkdir -p plugin/src/main; echo "class Door {}" > plugin/src/main/Door.java'
SCOPE_RECORDS="$bad_records" scope_case contract_tests_of_any_module PASS 'mkdir -p plugin/src/test; echo "class DoorTest {}" > plugin/src/test/DoorTest.java'
}

section_unreadable() {
# A change that cannot be read.
SCOPE_CLONE="" scope_case diff_clone_not_named "MERGE_GATE_CLONE" "$word"
SCOPE_CLONE="$work/nowhere" scope_case diff_no_clone "cannot read the change" "$word"
SCOPE_BASE="0123456789abcdef0123456789abcdef01234567" scope_case diff_base_not_in_clone "cannot read the change" "$word"
unrelated=$(in_clone commit-tree -m unrelated "$base_sha^{tree}")
SCOPE_BASE="$unrelated" scope_case diff_unrelated_history "cannot read the change" "$word"
SCOPE_BASE="ERROR" scope_case diff_base_unreadable "cannot read the base" "$word"
mkdir -p "$work/nopython"; printf '#!/bin/sh\nexit 9\n' | tee "$work/nopython/python3" > "$work/nopython/python"; chmod +x "$work"/nopython/*
SCOPE_PATH="$work/nopython:" scope_case no_python_refused "Python 3.11" "$word"

# The option names the clone as well, and the scope counts for a check-only run too.
SCOPE_CLONE="" scope_case option_clone_refuse "OUTSIDE  scripts/release.py" 'sed -i s,tags,refs, scripts/release.py' --plan "$small" --clone "$clone" --check-only
SCOPE_CLONE="" scope_case option_clone_pass PASS "$word" --plan "$small" --clone "$clone"
record_case record_behaviour_without_paths "behaviour needs its list" 'kinds = ["behaviour"]' '^kinds'
# A plan that allows behaviour passes, and the gate names the files that only a person can hold against the list.
card "documents (docs/**/*.md); behaviour (src/main/**)"
small_record 'kinds = ["documents", "behaviour"]
behaviour = ["src/main/**"]' '^kinds' > "$bad_records"
SCOPE_RECORDS="$bad_records" scope_case behaviour_named PASS 'sed -i "s/>= 8/>= 7/" src/main/Gate.java'
judged src/main/Gate.java behaviour_is_left_to_a_person
SCOPE_RECORDS="$bad_records" scope_case behaviour_in_another_place "OUTSIDE  scripts/install.sh" 'sed -i "s/^build()/COPY=1\nbuild()/" scripts/install.sh'
SCOPE_RECORDS="$bad_records" scope_case behaviour_not_owner_only "OUTSIDE  docs/decisions/0001-wolf.md" 'echo x > docs/decisions/0001-wolf.md'
}

# run_section <name>: on its own copy of the fixture, with the yes of the small plan. Its last line says that it got to its end.
run_section() {
  section="$1"; mkdir -p "$work/$section"; cp -r "$clone" "$work/$section/clone"; clone="$work/$section/clone"
  records="$work/$section/records.toml"; bad_records="$work/$section/bad.toml"; STUB_ANSWERS="$work/$section/answers.jsonl"
  card "$allowed"; small_record > "$records"
  "section_$section"
  echo "END $section, $failures failed"
}
all=$(sed -n 's/^section_\([a-z_]*\)() {$/\1/p' "$here/${0##*/}")
[ -n "$all" ] || { echo "no section found" >&2; exit 2; }
for section in $all; do
  while [ "$(jobs -rp | wc -l)" -ge "${GATE_TEST_JOBS:-4}" ]; do sleep 0.5; done
  run_section "$section" > "$work/$section.out" 2>&1 &
done
wait
for section in $all; do
  cat "$work/$section.out"
  grep -q "^END $section, 0 failed$" "$work/$section.out" || failures=$((failures + 1))
done
echo "$(cat "$work"/*.out | grep -c '^pass') passed"
if [ "$failures" -eq 0 ]; then echo "ALL PASS"; else echo "FAILED: $(cat "$work"/*.out | grep -c '^FAIL') in $failures section(s)"; exit 1; fi
