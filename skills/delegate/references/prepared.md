# Prepared execution

A trusted calling workflow prepares a private run using `python3 <D>/scripts/delegate.py prepare <harness> <prompt-file> --run-dir <run> --workflow <calling-skill-dir> --cwd <cwd> --permissions <policy> [--backend agent] [--schema <schema>] [--model M] [--effort E]`. It invokes Skill(delegate) inline with `--prepared <run>/request.json`. Require [v1](../schemas/request.schema.json). Resolve D independently of the caller's installation location.

Only run a request generated for the current authorized task. Check the actual paths and permission choice against the caller's contract. A schema checks shape, not authorization. Do not execute arbitrary supplied request files. On a prepared follow-up require the caller's explicit --follow file, same run and frozen policy. Respect any caller-owned resume cap.

Execute Shared launch in SKILL.md exactly once. Preserve the prompt, schema and output without interpretation. For Copilot or native agents the caller includes schema instructions in the prompt. All structured responses undergo local validation. Return the run path, turn, exit code, execution.json and response_file (if present) to the caller. Wait for the marker or agent completion before continuing the caller's next step. Do not show a second general report or self-invoke delegate.
