# D4.3c — Direct CLI qualification amendment

Owner approval: [issue #23](https://github.com/ziggkaizen/cspe-specification/issues/23#issuecomment-8268628792).
This amendment supersedes the T3 execution choice and hard token ceiling requirement in the earlier preflight for the initial descriptive pilot only. All other admission gates remain open unless separately evidenced and approved.

Use AGY 1.6.7 directly, model gemini-4-neon, existing Google subscription, zero additional paid spend, no fallback. Retain the balanced 9+9 allocations. Treat the previous token ceilings as monitored budget targets, not enforced caps; stop further dispatch when a target is reached or accounting is uncertain. Hard tool limits remain unresolved; do not silently waive them. Freeze exact phase and aggregate limits before scored execution.

Owner-provided help advertises --print, --no-server, --sandbox, --settings, --disable-slash-commands, --print-timeout and stream-json. None proves isolation, cancellation or per-turn token accounting. Account quota is not token usage. ACP is deferred to avoid a custom client.

First use `host_probe.py --direct --out <new ZIP outside repo>` for passive inventory. It invokes only allowlisted help/version commands, exports no raw output or paths, and never dispatches a model. A positive flag check is not runtime qualification. Inspect MCP and customizations locally; do not export credentials or global configuration.

Reuse smoke.py for synthetic material. Before active probes, establish independent containment (including direct file tools, shell, network and MCP), included-plan routing and owner release. Proposed maximum two fresh turns, five minutes each, no retries, no real project files. Stop on unauthorized access or uncertain billing. Verify actual cancellation separately; a timeout flag alone is insufficient. Preserve missing telemetry reasons. No scored run authorized. Q6/Q7 remain unchanged.

The active qualification and pilot runner are subsequent deliverables, not implemented by this passive inventory.
