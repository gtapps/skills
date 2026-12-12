#!/usr/bin/env bash
# Usage: prepare.sh harness plan-file [--model M] [--effort E]
set -euo pipefail
umask 077
skill=$(cd "$(dirname "$0")/.." && pwd)
core=${DELEGATE_DIR:-"$(dirname "$skill")/delegate"}
h=$1
plan=$2
shift 2
case "$h" in
  claude) backend=agent ;;
  codex|grok|copilot) backend=cli ;;
  *) echo "Unsupported read-only reviewer: $h" >&2; exit 2 ;;
esac
validate_options() {
  while (( $# )); do
    case "$1" in
      --model|--effort) shift 2 ;;
      *) echo "Unexpected option $1" >&2; exit 2 ;;
    esac
  done
}
validate_options "$@"
mkdir -p "$HOME/.claude/delegate-runs/reviews"
run=$(mktemp -d "$HOME/.claude/delegate-runs/reviews/$h-XXXXXXXX")
cat "$skill/prompt.md" "$plan" > "$run/prompt.md"
python3 "$core/scripts/delegate.py" prepare "$h" "$run/prompt.md" --run-dir "$run" \
  --permissions read-only --backend "$backend" --workflow "$skill" "$@"
