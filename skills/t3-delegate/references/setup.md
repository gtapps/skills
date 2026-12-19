# Connect an outside Claude Code resident to T3

For an existing Hermit, start with the operator-side `hermit-t3-setup` skill. Choose the relay for inbound chat and MCP for outbound delegation. Verify each direction separately if you need both.

Use this once per resident, from the same user, environment and launch directory as the running agent. A conversation through an ACP adapter and an installed skill do not grant the resident access to T3 tools.

## Choose a reachable endpoint

Copy the MCP URL from T3 Settings → Sharing & access. Follow [Outside agents](https://t3.codes/docs/outside-agents) and [Remote access](https://t3.codes/docs/remote-access).

### Host tmux

Use a separate shell as the resident owner with the same project directory and Claude configuration directory. When T3 runs on this host use its loopback MCP URL. For a remote server use its approved HTTPS URL. Run the Claude commands below in this shell. Leave the live pane alone.

### Docker

Use the actual container, runtime user and in-container project path. Verify that Claude configuration persists across recreation. Container loopback reaches the container. Prefer an existing authorized Tailscale HTTPS or T3 Connect endpoint. Check the T3 server's Sharing & access settings and, for Tailscale Serve, `tailscale serve status`. Preserve the advertised port, including a custom port like 8443. Avoid changing LAN access, publishing ports, mounting host credentials or enabling host networking.

Run the remaining client checks inside the resident, for example via `docker exec -it --user "$runtime_user" --workdir "$project" "$container" sh`. Verify the shell uses the same Claude configuration as the resident.

### Both runtimes

Set `T3_MCP_URL` in that shell to the verified URL ending in `/mcp`. On a direct server check discovery without credentials.

```sh
origin=${T3_MCP_URL%/mcp}
curl -fsS "$origin/.well-known/oauth-authorization-server" | jq -r .issuer
curl -sS --max-time 8 -o /dev/null -w '%{http_code}\n' "$T3_MCP_URL"
```

Check the issuer against the expected server and look for the unauthenticated challenge (401). Never disable TLS verification. For a Docker timeout check DNS, the actual egress source and the host firewall before changing authentication. Compose recreation can replace the bridge even when the IP stays the same. Recheck after recreation. Have the operator replace stale rules using only the verified interface, source, destination and TCP port. Avoid broad subnet exceptions.

## Authorize the client

Confirm the resident may access the T3 environment and its projects. A separate login permits revocation per resident. Do not rely on a project ID, local client scope or worktree as an access control boundary. Use separate environments where access must be isolated.

Check `claude mcp get t3` first. Reuse a matching connection. Resolve a conflicting URL with the operator. Run add only if missing and login only when needed.

```sh
claude mcp add --scope local --transport http t3 "$T3_MCP_URL"
claude mcp login t3 --no-browser
```

The operator completes sign-in privately. Obtain a fresh pairing code per resident from Sharing & access for the target environment or the matching CLI on the **T3 server**. Check `t3 auth pairing create --help` for supported scopes. For worker launches on 0.1.16 the operator can use `t3 auth pairing create --scope orchestration:read --scope orchestration:operate --ttl 5m`. If browser loopback points to a different machine, follow the CLI prompt for the redirect in the originating login terminal only.

Use Supervised unless the operator chooses another mode such as Auto. Verify the granted mode and the actual worker mode separately. Never copy another user's credentials, paste redirects into chat or approve a worker prompt on the operator's behalf. T3 documents a 30-day sign-in lifetime. Reauthorize on expiry and revoke unused grants in Sharing & access.

## Verify the return route

1. Confirm `claude mcp get t3` reports Connected. After an authorized reload check that the external MCP tools load. Use `t3_project_list` to match the assigned repository by its exact root on the T3 host. Register missing repositories deliberately. Keep private resident state out of the worker workspace.
2. With authorization, launch a disposable scratch run asking for a known answer without tools. Follow [completion](completion.md). Check that the resident can do other work, receive the notification and verify the answer. Request one correction on the same thread and verify the new run.
3. Separately verify [checkout selection](dispatch.md), project-specific dependencies and approvals before real work. Test the original conversation after its turn closes. If delayed replies cannot be delivered, retain the result as pending. A worker finishing proves only execution.
