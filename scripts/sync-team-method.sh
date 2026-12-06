#!/usr/bin/env bash
# Copy the standards the team-method plugin carries into its skill folder, as generated files.
# The standards in standards/ are the source of truth; the copies exist because an installed
# plugin can read only files inside its own folder.
#   scripts/sync-team-method.sh          write the copies
#   scripts/sync-team-method.sh --check  fail if any copy differs from its source (CI)
# Fails closed: a missing source fails.
set -u
cd "$(dirname "$0")/.." || { echo "FAIL: cannot enter the repository root"; exit 1; }
dest=plugins/team-method/skills/team-method/reference
mode="${1:-write}"
status=0
for f in ai_role_TPM.md clean-code-foundation.md gof-patterns.md; do
  src="standards/$f"
  [ -f "$src" ] || { echo "FAIL: missing source $src"; exit 1; }
  expected=$(printf '<!-- Generated from %s by scripts/sync-team-method.sh. Do not edit here. Relative links resolve in the standards repository. -->\n\n' "$src"; cat "$src")
  if [ "$mode" = "--check" ]; then
    [ -f "$dest/$f" ] || { echo "FAIL: $dest/$f is missing"; status=1; continue; }
    [ "$(cat "$dest/$f")" = "$expected" ] || { echo "FAIL: $dest/$f differs from $src; run scripts/sync-team-method.sh"; status=1; }
  else
    mkdir -p "$dest" && printf '%s\n' "$expected" > "$dest/$f" || { echo "FAIL: cannot write $dest/$f"; exit 1; }
  fi
done
[ "$status" -eq 0 ] && echo "team-method copies: $([ "$mode" = "--check" ] && echo in sync || echo written)"
exit "$status"
