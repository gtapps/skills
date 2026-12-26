# Dispatch

Resolve the caller's requested providers, models and effort against T3 capabilities before launch. Honor the permitted runtime mode. Stop on unavailable selections or required controls. A review role alone cannot enforce read-only access. Verify actual selections on return and disclose anything unverifiable. Never silently substitute.

Provide only the task, acceptance criteria, allowed actions, constraints, stop conditions and evidence to return. Include repository, base, reviewer policy and frozen plan verbatim or by verified accessible path with digest when applicable. Exclude credentials, private history and unrelated task data.

Reuse existing issue threads. From elsewhere queue the next stage on the verified thread with `t3_thread_send` and `mode: "queue"`. Explicitly authorize requested child reviews and checks. Stop on ambiguous identity.

Save a distinct clientRequestId before each MCP launch or send. Reconcile uncertain replies with the identical request and ID. Never duplicate pending work.

## Inside T3

Check `orchestrator_capabilities` once before the first T3 delegation. Use `delegate_task` with `isolation: "worktree"` for a separate checkout from the current committed HEAD. Uncommitted edits stay behind. Use shared isolation only for compatible assignments on the same checkout. Use `t3_thread_launch` for explicitly requested new top-level threads.

## Outside T3

Use authorized external MCP. Check capabilities and project identity. Keep residents at their launch root. Honor task, helper and checkout rules. Stop if required routes are unavailable. ACP alone cannot guarantee completion.

## Top-level threads inside or outside T3

For top-level launches use `t3_thread_launch` with explicit `projectId`, `modelSelection` and `workspaceStrategy`. For read-only investigations, resolve the exact project checkout and use `root` only when the caller authorizes sharing. Require the worker to verify the root and revision. Shared access grants no permission to edit and does not enforce read-only behavior. Stop if required controls are unavailable.

When launching for a verified requesting T3 conversation, set `delegatedFrom` to its `environmentId`, `threadId` and `title`. Omit it when the origin is unknown or outside T3. Never infer a parent from the checkout.

For an exact local base choose `worktree` with `baseRef` and `startFromOrigin: false`. Where required, obtain an eligible isolated checkout beneath the resident workspace and bind `existing_worktree` with its absolute `worktreePath`. Verify T3 recognizes it. Require the worker to check path, branch and base before edits. For an explicitly disposable, repository-free probe use `scratch: true` alone in place of project and workspace.

## Outside CLI alternative

If explicitly selected and permitted, the host CLI can launch a new checkout with `t3 thread start <project> - --worktree <base> --provider <id> --model <slug> --wait --json` and a brief on stdin. Pass requested options. Never use this for a required existing checkout. Check host authority separately. Exit 2 needs input, 1 means failure or stop. Preserve the thread identity for `t3 thread send`.
