#!/usr/bin/env bash
# Collect independently even when the executor failed. Do not copy stale claims.
set -euo pipefail
umask 077
exec python3 "$(dirname "$0")/portable.py" lock "$BASH" "$0" "$@" <<'LOCKED'
RUN=$1
WT=$(jq -er .worktree "$RUN/freeze.json")
BASE=$(jq -er .grounded_sha "$RUN/freeze.json")
turn=$(jq -r '.resumes + 1' "$RUN/freeze.json")
rm -f "$RUN/result.json" "$RUN/git.json"
python3 "$(dirname "$0")/portable.py" evidence "$WT" "$BASE" > "$RUN/git.json.tmp" 2> "$RUN/git.json.err"
mv "$RUN/git.json.tmp" "$RUN/git.json"
if jq -e --argjson t "$turn" '.turn==$t and .status=="completed" and .exit_code==0' "$RUN/execution.json" >/dev/null; then
  printf -v response '%s/turns/%03d/response.md' "$RUN" "$turn"
  jq -e . "$response" > "$RUN/result.tmp"
  mv "$RUN/result.tmp" "$RUN/result.json"
fi
LOCKED
