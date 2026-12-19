# Hermit to T3 over external MCP

Confirm the operator wants this resident to access the target environment. A grant can cover every project there. Check the owner and persistent Claude configuration before recommending any login. Use the installed T3 client setup guide when available. Otherwise consult [T3 outside agents](https://t3.codes/docs/outside-agents) and the installed CLI help.

## Host tmux

Use a separate shell with the resident's user, launch directory and Claude configuration. Prefer the local T3 loopback endpoint for a co-located server. Verify a remote endpoint from this host. Do not send setup commands into the live Claude pane.

## Docker

Check in the actual container as the runtime user in its project directory. Verify Claude configuration survives recreation. Use an existing approved HTTPS endpoint reachable from the container. Inspect the target server's Tailscale Serve mapping or T3 Connect URL. Preserve the advertised port. Container loopback cannot reach host T3.

If HTTPS times out after recreation, compare the actual egress IP and bridge with host routes and firewall logs. A new Compose bridge can invalidate an interface-specific rule even with the same IP. Report the narrow replacement and stale rule to the operator. Never broaden network access or change login to fix a timeout.

## Verify from the selected runtime

1. Check DNS, TLS for HTTPS, OAuth discovery and the unauthenticated MCP challenge. Inspect only the URL and status from `claude mcp get t3`. Reuse a matching server. Leave registration and authentication to the operator. Obtain pairing codes on the target T3 server, one per resident. Keep codes and redirects out of chat. Confirm the selected grant mode, including Auto when requested.
2. After any authorized reload confirm actual tool discovery and expected project visibility in the running session. Recheck connectivity after container recreation before repeating sign-in.
3. For an authorized smoke test use the T3 delegation tool with a disposable scratch worker on the requested model. Verify the actual runtime mode, an independent reply while waiting, automatic completion, a correction in the same worker thread and the independently checked result. Record which conversation received it. A terminal test proves only terminal delivery.
