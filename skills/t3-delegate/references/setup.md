# Connect an outside Claude Code resident to T3

Use this once per resident, from the same user, environment and launch directory as the running agent. A conversation through an ACP adapter and an installed skill do not grant the resident access to T3 tools.

## Choose a reachable endpoint

Copy the MCP URL from T3 Settings → Sharing & access. Follow [Outside agents](https://t3.codes/docs/outside-agents) and [Remote access](https://t3.codes/docs/remote-access).

- On the server host, use the local loopback URL.
- In a bridge-networked container, loopback belongs to that container. Use an authorized HTTPS endpoint such as Tailscale HTTPS or T3 Connect. Keep the existing server and environment. Check the chosen port and intended audience before sharing. Avoid public exposure, host networking and mounting the host's T3 data.
- From the actual runtime, check DNS, TCP, certificate trust and the OAuth issuer. For an origin without the `/mcp` suffix, run `curl -fsS "$origin/.well-known/oauth-authorization-server"` and compare the issuer to the HTTPS origin. A host-only success or a DNS match leaves connectivity unverified. A timeout calls for a route and firewall check. Never disable TLS verification.

## Authorize the client

Confirm the resident may access the T3 environment and its projects. A separate login permits revocation per resident. Do not rely on a project ID, local client scope or worktree as an access control boundary. Use separate environments where access must be isolated.

For a local Claude Code registration, set `T3_MCP_URL` to the verified endpoint including `/mcp`. Check for an existing server first. Preserve existing settings and use the resident's persistent configuration volume.

```sh
claude mcp add --scope local --transport http t3 "$T3_MCP_URL"
claude mcp login t3 --no-browser
```

The operator completes sign-in privately. Start with Supervised for worker launches. Never copy another user's credentials, paste redirects into chat or approve a worker prompt on the operator's behalf. T3 documents a 30-day sign-in lifetime. Reauthorize on expiry and revoke unused grants in Sharing & access.

## Verify the return route

1. In a fresh session check that the external MCP tools load. Use `t3_project_list` to match the assigned repository by its exact root on the T3 host. Register missing repositories deliberately. Keep private resident state out of the worker workspace.
2. With authorization, launch a disposable scratch run asking for a known answer without tools. Follow [completion](completion.md). Check that the resident can do other work, receive the notification and verify the answer. Request one correction on the same thread and verify the new run.
3. Separately verify [checkout selection](dispatch.md), project-specific dependencies and approvals before real work. Test the original conversation after its turn closes. If delayed replies cannot be delivered, retain the result as pending. A worker finishing proves only execution.
