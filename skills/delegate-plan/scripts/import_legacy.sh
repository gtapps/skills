#!/usr/bin/env bash
# Explicitly adopt a finished pre-v1 CLI run for a follow-up. No model invocation.
set -euo pipefail
umask 077
exec python3 "$(dirname "$0")/portable.py" lock "$BASH" "$0" "$@" <<'LOCKED'
run=$1
skill=$(cd "$(dirname "$0")/.." && pwd -P)
cd "$run"
test ! -e request.json && test ! -e delegate.json && test ! -e execution.json || exit 2
test -s git.json && test -s session.txt && test -s prompt.md || exit 2
saved=$(jq -er .run_dir freeze.json)
[[ "$saved" = /* && "$saved" -ef "$run" ]] || exit 2
jq -e '(.executor=="grok" or .executor=="copilot" or .executor=="codex") and .resumes < .max_resumes' freeze.json >/dev/null
test -d "$(jq -er .worktree freeze.json)"
cp "$skill/result.schema.json" frozen.schema.json
jq --arg run "$run" '{version:1,harness:.executor,model,effort,cwd:.worktree,run_dir:$run,
    permissions:"auto",backend:"cli",prompt_file:($run+"/prompt.md"),
    output_schema:($run+"/frozen.schema.json")}' freeze.json > request.json
cp request.json delegate.json
jq '{version:1,turn:(.resumes+1),status:"legacy",harness:.executor}' freeze.json > execution.json
mkdir legacy
for f in git.json result.json freeze.json; do
  if [ -f "$f" ]; then cp "$f" legacy/; fi
done
if [ -f executor.log ]; then mv executor.log legacy/executor.log; fi
LOCKED
