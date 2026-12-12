#!/usr/bin/env bash
# Collect independently even when the executor failed. Do not copy stale claims.
set -euo pipefail
umask 077
RUN=$(realpath "$1")
exec 9>"$RUN/lock"
flock -n 9 || exit 2
source "$(dirname "$0")/_write_git_json.sh"
WT=$(jq -er .worktree "$RUN/freeze.json")
BASE=$(jq -er .grounded_sha "$RUN/freeze.json")
turn=$(jq -r '.resumes + 1' "$RUN/freeze.json")
rm -f "$RUN/result.json" "$RUN/git.json"
write_git_json
test -s "$RUN/git.json"
if jq -e --argjson t "$turn" '.turn==$t and .status=="completed" and .exit_code==0' "$RUN/execution.json" >/dev/null; then
  printf -v response '%s/turns/%03d/response.md' "$RUN" "$turn"
  jq -e . "$response" > "$RUN/result.tmp"
  mv "$RUN/result.tmp" "$RUN/result.json"
fi
