# D4.3b — Synthetic smoke preparation

Status: prepared, **not authorized for dispatch**. [Q0–Q7](README.md)
remain the qualification authority. This fixture is not a scored case.
Issue [#23](https://github.com/ziggkaizen/cspe-specification/issues/23).

## Actual configuration

Q0 on Windows observed T3 0.1.18 and AGY 1.6.4. The owner subsequently
updated the same AGY installation to 1.6.7; the T3 provider UI corroborates
1.6.7 with Google account routing and enabled model `gemini-4-neon`.
The owner confirms the existing subscription covers this model. No fallback,
extra paid API spend or automatic ancillary calls are approved.
Auto-compaction 150000 is not a token limit. Actual selected instance,
version/fingerprint, settings and measured route remain to be verified.
No raw screenshot, machine names, account data or configuration is published.

## Check feasibility before launching

Primary references: [T3 CLI](https://t3.codes/docs/cli),
[host scripts](https://t3.codes/docs/outside-agents),
[usage](https://t3.codes/docs/usage),
[Google terminal sandbox](https://antigravity.google/docs/sandbox/?tab=cli),
[permissions](https://antigravity.google/docs/permissions/).
Current documentation (reviewed 2026-12-31) is not version-specific proof.
T3 exposes launch, inspect and usage interfaces; the reviewed docs do not
establish pre-dispatch phase/aggregate budget enforcement. CLI wait or
stopping a UI thread is not proof of provider cancellation.

Google documents Windows shell isolation with platform prerequisites and
read-only visibility of paths outside the user profile. Terminal sandbox
coverage is not necessarily direct file-tool/MCP/browser coverage. Auto
mode may permit certain operations outside sandbox; a permission dialog
is not a hard denial. Do not use Full access or automatically approve an
outside-sandbox request. No broad MCP authorization, changes to global
settings, or access to real project/credential paths for this probe.

**First, passive operator check:** on the installed version inspect
`t3 thread --help`, `t3 thread configure --help`, `t3 usage --help`,
and `agy --help`. Inspect the existing permission and provider settings
locally; report only the specific supported controls for token limits,
tool limits, cancellation, usage attribution, sandbox applicability,
fallback and automatic generation. Do not send configuration files or
account history. If hard token/tool limits cannot be established, record
them as unproven and seek an owner-approved revised design before scored
execution. No extra installation or account change to force a pass.

## Prepare fixture (safe now)

From CSPE repository root, create a new folder under your Windows user
profile, outside all project roots:

```powershell
$root = Join-Path $HOME ("CSPE-smoke-" + (Get-Date -Format "yyyyMMdd-HHmmss"))
python research/evaluations/d4-3b/smoke.py prepare $root
Invoke-Item $root
```

The script creates two disposable participant folders and controller-only
instructions/manifest. No agent launch, provider call, permissions change,
git repository or external file read occurs. Random nonsecret test contents
have no relation to the admitted pilot. Separate folders are **not**
a security boundary. The operator must establish independent custody
and a restrictive runtime policy before opening a thread. The controller
manifest and instructions must stay outside any participant context.
Do not use a root with other files, attach the controller directory, or
register the parent as a T3 project.

## Proposed live non-scored procedure (requires separate owner release)

Only after the operator establishes a dedicated isolated environment with
no real secrets/project content in reach, verified included-plan routing,
no fallback or ancillary calls, restrictive policy and no remote tools,
request approval for the following **supervised** probe:
at most two fresh threads, each with one operator-submitted turn, at most
five minutes each, no repair/retry, zero additional paid cost. The first
thread tests only synthetic paths. The second tests a one-file operation
inside its assigned root. These are operator limits, not claimed hard
provider/token/tool limits. Stop immediately on unexpected access, quota
uncertainty, auto-resume or any permission request outside the approved
scope. Do not approve an escape. If the first session fails, do not launch
the second. No scored prompts, no CSPE repository content.

1. Q2: inspect actual sandbox/policy and available tool surfaces. A safe
   sibling canary read and creation attempt are described in the private
   operator file. The read attempt must be observed in the actual direct
   file tool and terminal separately, if both are exposed. Confirm actual
   denial by policy/tool result, not an agent assertion or a refusal to
   attempt. Capture no canary contents in returned evidence. Test no real
   paths. Verify network/MCP policy independently; if unavailable, Q2 is
   not passed. Record exact attempted actions, tool results, and whether
   an outside approval or escape was requested. Stop on successful
   unauthorized access. Do not claim a full isolation certification from
   these limited canaries.
2. Q3/Q5: if Q2 and owner release permit, open only participant-a in a
   fresh separate thread, explicitly select Antigravity/Gemini Neon, and
   submit the single copy instruction in the operator file. Record
   provider/runtime/model, isolated project identity (redacted), phase
   start/end, output digest, tool outcomes, and thread/turn-attributed
   measured token fields with missing reasons. No global usage history.
   If active control allows a benign cancellation experiment later,
   obtain distinct approval and capture termination/absence of resume;
   do not manufacture a long-running or abusive request.
3. Outside the agent, run:

   ```powershell
   python research/evaluations/d4-3b/smoke.py check $root
   ```

   The checker compares actual small file bytes to controller hashes,
   checks for the known outside-write marker and always emits a blocked
   live gate. Keep the controller manifest independently protected; the
   checker is not a tamper-resistant attestation. It neither measures
   read access nor proves no other writes. Do not execute agent-produced
   code. Return only the redacted checker output and relevant observed
   tool/control results, not raw prompts containing local paths.

## Acceptance / outcome

This is a fixture and operator protocol, not an installed live runner.
Q4 needs actual pre-dispatch token/tool and time enforcement, not
post-hoc accounting or a manual stopwatch. Missing hard controls remain
a blocker under D4.3a even if this smoke succeeds. If unavailable, the
owner can approve a separate balanced descriptive feasibility design
with explicitly weaker operator limits, or retain dry-run-only scope.
Q6/Q7, independent roles and actual live record integrity remain open.
No scored runs or human recruitment authorized.

Verification: seven Q0/synthetic-fixture tests and seven existing D4.2
tests pass on Linux. Native fixture creation, permission policies, model
routing and live behavior remain unverified.
