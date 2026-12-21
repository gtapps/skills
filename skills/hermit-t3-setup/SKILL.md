---
name: hermit-t3-setup
description: Set up or troubleshoot T3 Code for tmux or Docker Hermits, audit compatibility after a relay release, or update T3 ACP adapters across providers. Use for inbound hermitd-relay ACP chat, direct commands, idle notices, reconnect, or explicitly requested outbound T3 MCP access. Operator-side only.
---

# Connect and maintain Hermits in T3

Work from the operator side. In this fleet d0m is the Desktop and gtapps-node-1 is the usual T3 server. Verify both. Execute on the environment hosting the resident. Keep its Claude session, knowledge, Discord, Remote Control, existing feeders and operator settings intact. Do not start another Claude resident, expose a port, install a daemon or copy credentials.

## Choose a mode

- **audit** for “relay got updated, do we need to update anything?” or compatibility checks. Follow [adapter maintenance](references/upgrade.md) read-only.
- **update** for an explicit request to reconcile T3 adapters. Follow [adapter maintenance](references/upgrade.md) after the checks below. Apply the single-resident checks separately for each selected provider.
- **setup** for initial connections and troubleshooting. Choose the direction below.

## Choose the requested direction

- **Talk to a Hermit from T3**, including agent names, direct command results, optional idle notices and reconnects. Follow [relay setup](references/relay.md). Ordinary inbound chat needs no outbound T3 grant. Enable command mapping only on request. Confirm trust separately before allowing tool messages to issue commands.
- **Let a Hermit launch T3 workers** or repair an existing outbound connection. Follow [MCP setup](references/mcp.md). Leave providers, relay and feeders alone.
- **Both** when requested. Verify each separately, then test a delayed worker result after the acknowledged turn ends normally. Distinguish resident wake-up and open-turn delivery from this test. By default, expect immediate delivery in the original ACP v2 conversation while connected with no prompt open. Use `--late-results=hold` to defer delivery even on v2. In hold mode, verify the result stays pending and arrives on the next message in that conversation. If the route closes, keep the result pending for the same conversation. Never redirect it or claim that idle reconnect proves unsolicited delivery.

## Check before changing anything

- Read the target's instructions, installed hermitd-ops skill and local policy. For ACP also read the installed channel-setup skill, relay CHANGELOG, README and docs/setup.md. Follow the installed release over examples here. For ACP, verify core 1.4.64+ and relay 0.0.6+ in the running runtime and confirm the provider uses the matching adapter. Upgrade and restart the relay and adapter together with operator approval. The 0.0.6 upgrade requires no config.json changes. Resolve exactly one host, project root and resident. Check `hermitd-ops status <name>` for running, ready, idle, Docker health and input drift. Stop on failed health. Defer interruptions while busy.
- Identify the runtime from the running process and container membership. A tmux pane inside Docker takes the Docker path. Inspect the owner, T3 version and project. For ACP also inspect the provider instance, channel registration, plugin versions, relay process, feeder and file modes. Filter outputs, never dump settings, transcripts, environment or secrets. Use live Hermitd (tmux) and GTApps (Docker) as structural references only. If already wired, reuse the existing thread and verify instead of duplicating anything.
- Before changing Docker inputs, follow the installed Hermitd docker-customize skill on the host. Keep generated files untouched. Use the operator override for mounts and the local entrypoint hook for boot work. Validate Compose and hook syntax before approval. Reuse existing skill mounts. A Claude MCP registration alone requires no image change.
- Ask before changing agent configuration or T3 settings. Back up each configuration before modification outside discovery and Git with restrictive permissions. Show the exact proposed Docker input diff and get explicit approval before changing it. Change only the intended key and verify the diff. Do not restart by default. Obtain separate restart authorization for this target. Never answer resident prompts, modify protected config directly, edit caches or change authentication.
