#!/usr/bin/env bash
# Reserve a plan resume. Repeating an interrupted handoff reuses the same slot.
set -euo pipefail
umask 077
exec python3 "$(dirname "$0")/portable.py" lock "$BASH" "$0" "$@" <<'LOCKED'
run=$1
cd "$run"
test -s session.txt || { echo "No session ID" >&2; exit 2; }
turn=$(jq -er 'select(.status != "running") | .turn' execution.json) ||
  { echo "Turn still running" >&2; exit 2; }
resumes=$(jq -er .resumes freeze.json)
trap 'rm -f follow.tmp' EXIT
printf '%s\n' "${2:-continue}" > follow.tmp
if jq -e '.executor=="copilot" or .executor=="claude"' freeze.json >/dev/null; then
  printf '\nReply only with the object required by this schema.\n' >> follow.tmp
  cat frozen.schema.json >> follow.tmp
fi
if (( resumes == turn )); then
  cmp -s follow.tmp follow.md || { echo "A different instruction is pending. Inspect $run/follow.md." >&2; exit 3; }
  echo "Reusing pending turn $((turn + 1))" >&2
  echo "$((turn + 1))"
  exit 0
fi
jq -e --argjson turn "$turn" '.resumes < .max_resumes and .resumes+1==$turn' freeze.json >/dev/null ||
  { echo "Resume cap or inconsistent turn" >&2; exit 2; }
mv follow.tmp follow.md
# Keep the prior verified artifacts with their turn if the host stops here.
printf -v prior 'turns/%03d' "$turn"
mkdir -p "$prior"
for file in result.json git.json; do
  if [ -f "$file" ]; then cp "$file" "$prior/$file"; fi
done
jq '.resumes += 1' freeze.json > freeze.tmp
mv freeze.tmp freeze.json
rm -f result.json git.json
echo "$((turn + 1))"
LOCKED
