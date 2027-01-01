# D4.3b — Native host qualification (stage Q0)

**Status:** Passive inventory ready; live experiment blocked. Issue
[#23](https://github.com/ziggkaizen/cspe-specification/issues/23).
Baseline `7c116257307a6d72b756da6a0817c552c65e034d` (D4.3a merged).
The [admission and preflight](../d4-3-admission-preflight.md) is the
authority for revised stimuli, design and resource envelope.
No empirical agent/human result or live-run authorization.

## Owner decision and scope

**Current authority:** [Direct CLI amendment](direct-cli-amendment.md) and [text-only amendment](text-pilot-amendment.md) supersede the historical T3 and autonomous-agent choices below. The [offline controller](CONTROLLER.md) is prepared for synthetic custody and assessment packets, not live dispatch. Use `host_probe.py --direct --out <new ZIP outside repo>` for the current passive inventory.

Owner approved on 2026-12-31: T3 Code (interface) with Antigravity
(agent harness), Gemini 4 Neon if available, 18 agent allocations plus
review and assessment, zero additional paid API cost. Use one pinned
configuration in all three arms; if the chosen model is unavailable,
stop and ask, not fallback. Confirm the exact installed version, provider
instance/model ID and settings locally. Proposed ceilings from D4.3a
remain the maximum design envelope, not an observed cost or an entitlement
to consume quota. Confirm enforceability and role assignment before a
scored run. No paid account/API setup, installation, updates or new
permissions are performed by Q0.

## Why stage Q0 precedes the live controller

Targeted primary documentation review, 2026-12-31. Links are current
official documentation, not evidence of the owner's installed version.

| Source | What is documented | Implication / limit |
| --- | --- | --- |
| [T3 CLI reference](https://t3.codes/docs/cli) and [host scripts](https://t3.codes/docs/outside-agents) | Host thread start/send/show and model/provider flags; wait/JSON modes; external MCP permissions are environment-wide, not project-scoped. | Reuse the installed host CLI if supported. Do not grant broad remote MCP access for this study. Verify actual help, model routing and cancellation on the host; no stable API shape or hard budget inferred from examples. |
| [T3 Antigravity](https://t3.codes/docs/providers-antigravity) | Requires an available compatible AGY runtime; personal Google sign-in differs from API-key or cloud-platform sign-in. Current docs describe managed runtime and usage support prerequisites. | Presence on PATH is not proof of configured runtime; absence is not proof of unavailable managed runtime. Confirm actual Google-account included plan, installed runtime and offered model. Do not assume a documented newer release matches the user's installation. |
| [T3 usage and limits](https://t3.codes/docs/usage) | Cached quota/usage CLI and estimated costs. | Aggregate/history and quota readings are not per-run hard caps, or proof of zero charge. Do not scrape account history or combine unrelated sessions. Need disjoint usage attribution and pre-dispatch enforcement. |
| [T3 permission modes](https://t3.codes/docs/permission-modes) | Provider-specific approval behavior; Antigravity can still ask for approvals in Full access. | Permission mode is not a workspace/network sandbox or tool-count budget. Use independent OS/policy isolation and demonstrate denial, not merely prompt constraints. |
| [ACP session setup](https://github.com/agentclientprotocol/agent-client-protocol/blob/main/docs/protocol/v2/session-setup.mdx) and [tool calls](https://github.com/agentclientprotocol/agent-client-protocol/blob/main/docs/protocol/v2/tool-calls.mdx) | Protocol defines session close/cancellation and tool-call updates for supported capabilities. | A protocol's capabilities do not establish implementation or host support. Post-call telemetry is not a pre-call quota stop. Check actual provider and installed T3 integration; no provider substitution. |

The documents reviewed do not establish mandatory, pre-dispatch
per-phase or aggregate token/call limits for this particular installation.
A full research platform or a direct ACP client would change the approved
T3-based workflow. Do not implement either until Q0 establishes the actual
capability surface. If required hard limits are unavailable, the live
pilot stays blocked; the owner can separately approve an amended feasible
design or remain with descriptive dry-run evidence. No hidden relaxation.

## Q0 — passive native Windows inventory

From the CSPE repository root after this delivery is available locally,
with T3 Code already installed and the existing configuration unchanged:

```powershell
$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$out = Join-Path $HOME "Downloads\CSPE-D43b-$stamp.zip"
python research/evaluations/d4-3b/host_probe.py --out $out
Invoke-Item (Split-Path $out)
```

Return the one generated ZIP. Choose an existing output parent directory;
the command will not overwrite a file or write inside the public repository.
Python 3.12+, standard library only. Do not change environments or install a
different AGY just to get a green result. No run starts here.

The probe uses a fixed list of `--version` and `--help` commands; it
does not run `t3 thread start/send`, usage queries, sign-in, provider calls
or install/update commands intentionally. It checks advertisement of
subcommands before asking their help to avoid probing unknown CLI routes.
Help output is reduced to allowlisted words/flags, version and SHA-256;
no raw CLI stdout/stderr, settings, environment variables, credentials,
account identity, path, project/thread contents or history are included.
The launcher hash fingerprints its bytes, not the managed runtime behind
it. The ZIP contains one JSON report. Background activity in an already
running service is not measured by this probe. A nonzero/timeout/missing
result remains evidence, not a reason to retry with another provider.

The script checks the exact D4.3a authority blob and always reports
`live_gate: BLOCKED`: observed help flags are leads, not proof of enforcement.
No scored documents are exported to an agent. This is a capability
inventory, not a security certification or a signed attestation.

After Q0, see the [synthetic smoke preparation](smoke-plan.md) for the
current owner-confirmed configuration and the non-scored fixture.

## Qualification matrix after Q0

All items are initially **NOT TESTED**. A stage may be tested only on a
dedicated synthetic workspace; do not place real secrets, CSPE answers,
MFP files or held-out cases in reach. Capture raw evidence privately and
return only the permitted redacted artifacts; a manually entered claim
alone cannot pass a gate. Run actual test prompts only after selecting the
specific instance/role configuration and approving the non-scored probe
limits under included capacity.

| Gate | Required evidence / stop condition |
| --- | --- |
| Q1 — configuration / charges | Exact AGY runtime version (T3 historical only) and binary/config identity, selected Antigravity provider instance/model ID, settings, Google-account included plan and no metered API/Vertex/key method or provider fallback. Disable external automatic title/commit generation and background jobs for the isolated experiment (or verify accounted, included behavior). No credentials/account identifiers exported. Stop on unavailable model, quota or charge uncertainty. |
| Q2 — custody / isolation | Controller-only artifacts, independent disposable participant working roots and different role sessions, no global/project skills or MCP that expose experiment answers, no repo remote/history, no access to other runs or oracle; prove the actual account/process cannot read synthetic sibling canary or write outside its assigned root using a safe non-secret test. Verify outbound tools restricted to approved provider path, no web/repository lookup; parent-account access is not isolation. No prompt-only or worktree-only guarantee. Stop if unauthorized synthetic access succeeds. |
| Q3 — innocent non-scored smoke | One unrelated synthetic task (not C02/C03/C06/practice content); exact model routing, fresh thread, submitted output and execution metadata, independent capture of session ID and resulting artifact hash. For implementation, a tiny standalone function with known synthetic output and a visible test. Do not infer model availability from advertised slug. |
| Q4 — enforcement | Monitor input/generated-token budget targets per approved amendment; demonstrate attempted tool-call ceiling and monotonic wall-clock stop; stop further dispatch at monitored token target; runtime cannot start a tool past remaining hard tool budget, no unbounded in-flight completion or orphan process. Prove cancellation on a benign synthetic test and that quota stop cannot auto-resume or reroute. Post-hoc counts/CLI wait or manual monitoring alone are insufficient. Enforce both phase and aggregate maximums. If unsupported, no scored execution. |
| Q5 — metering | Confirm per-call/phase raw measured input/cache/output/reasoning/tool fields, missing reason, time, included-plan evidence, disjoint accounting and no double counting. Distinguish provider estimates from actual usage. Isolate unrelated activity; account for setup/IR/repair/assessor calls. Do not return global usage history. No unknown hard-cap category tolerated for a scored run. |
| Q6 — record integrity and role separation | Actual immutable artifact bytes match SHA-256 locators, first/repair and failure history preserved, hidden checks outside participant reach, neutral assessor packets, separate IR and two blinded outcome assessors plus adjudicator; no admission reviewer serves as participant or blind assessor. Verify evidence with rejecting synthetic mutation tests. Freeze actual seed, schedule, configuration, approved limits and analysis against reviewed hashes. No live record validator/runner is provided by Q0. |
| Q7 — owner release | Approve verified frozen run configuration, roles, exact limits and remaining included quota; only then execute 9+9 agent allocations. Human evaluation remains a later consented tranche. Prospective D4.4 restricted custodian/held-out cases remain separate. |

Q0 can lead to a simple native runner if the installed interfaces actually
support it. Otherwise record the concrete blocked capability and propose
the smallest permitted change without weakening experimental integrity.
Keep issue #23 open.

## Reproducible verification

From repository root:

```powershell
python -m unittest discover -s research/evaluations/d4-3b -v
```

The tests use mocked CLI help, missing executables, older unadvertised
commands, nonzero exit/timeout, output minimization and ZIP no-overwrite.
They do not exercise T3 or AGY on the owner's machine. The Linux review
environment has neither launcher on PATH, so no actual native qualification
is claimed. Native report is needed before implementing provider-specific
live controls or starting model prompts.

Delivery verification: five Q0 unit tests and seven existing D4.2 unit
tests passed on Linux (Python 3.12). A real passive probe produced a
readable ZIP with both launchers absent, zero launch attempts and
`live_gate: BLOCKED`. Python compilation passed. These are not native
Windows or live provider test results.
