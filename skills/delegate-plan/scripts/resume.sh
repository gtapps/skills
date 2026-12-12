#!/usr/bin/env bash
# Reserve a plan resume before handing the follow-up to delegate.
set -euo pipefail
umask 077
run=$(realpath "$1")
exec 9>"$run/lock"
flock -n 9 || exit 2
test -s "$run/session.txt" || { echo "No session ID" >&2; exit 2; }
jq -e --slurpfile state "$run/execution.json" '
  .resumes < .max_resumes and .resumes+1==$state[0].turn and $state[0].status!="running"
' "$run/freeze.json" >/dev/null || { echo "Resume cap or pending turn" >&2; exit 2; }
printf '%s\n' "${2:-continue}" > "$run/follow.md"
if jq -e '.executor=="copilot" or .executor=="claude"' "$run/freeze.json" >/dev/null; then
  printf '\nReply only with the object required by this schema.\n' >> "$run/follow.md"
  cat "$run/frozen.schema.json" >> "$run/follow.md"
fi
jq '.resumes += 1' "$run/freeze.json" > "$run/freeze.tmp"
mv "$run/freeze.tmp" "$run/freeze.json"
rm -f "$run/result.json" "$run/git.json"
