#!/usr/bin/env bash
# Copy the standards the team-method plugin carries into its skill folder, as generated files.
# The standards in standards/ are the source of truth; the copies exist because an installed
# plugin can read only files inside its own folder.
#   scripts/sync-team-method.sh          write the copies, and remove any stray file
#   scripts/sync-team-method.sh --check  fail if a copy differs, is missing, or a stray file exists (CI)
# Fails closed: a missing source, an unknown option or an unwritable folder fails.
set -u
cd "$(dirname "$0")/.." || { echo "FAIL: cannot enter the repository root"; exit 1; }
dest=plugins/team-method/skills/team-method/reference
files="ai_role_TPM.md clean-code-foundation.md gof-patterns.md"
[ $# -le 1 ] || { echo "FAIL: too many arguments"; exit 1; }
mode="${1:-write}"
case "$mode" in write | --check) ;; *) echo "FAIL: unknown option '$mode'; use --check or no option"; exit 1;; esac

status=0
for f in $files; do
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

# A file in the copies folder that no source produces is stale.
if [ -d "$dest" ]; then
  for path in "$dest"/*; do
    [ -e "$path" ] || continue
    base=$(basename "$path")
    case " $files " in
      *" $base "*) ;;
      *) if [ "$mode" = "--check" ]; then echo "FAIL: stray file $path"; status=1
         else rm -f "$path" || { echo "FAIL: cannot remove $path"; exit 1; }; fi ;;
    esac
  done
fi

[ "$status" -eq 0 ] && echo "team-method copies: $([ "$mode" = "--check" ] && echo in sync || echo written)"
exit "$status"
