# D4.3d — Offline controller and evidence custody

Status: **implementation for synthetic preparation and offline review only**.
Authority: [D4.1](../d4-1-evaluation-protocol.md),
[D4.2 kit](../d4-2/README.md), [issue #23](https://github.com/ziggkaizen/cspe-specification/issues/23),
[direct CLI amendment](direct-cli-amendment.md) and
[text-only amendment](text-pilot-amendment.md).

This layer introduces **no model dispatch** and **does not execute model-generated code**.
It is not an experimental release, independent review or security certification.
The original D4.2 pilot format stays authoritative. All receipts retain
`live_gate=BLOCKED` until separately admitted instruments, roles, resources,
routing, cancellation and custody have been verified and frozen.

## Components

- `request.py`: exact participant-file allowlists; no hidden oracle, canonical
  case mapping, reviewer packets or other arms.
- `controller.py prepare`: verifies current source pins, D4.2 draft evidence,
  18 balanced `agent-reduced` allocations, and the complete pristine draft
  inventory regenerated from the checked source and recorded seed. A locally
  rehashed modified bundle is rejected. Prepare and validate on the same OS
  (D4.2 text files use native line endings). Emits a single private request.
- `agy_evidence.py`: fail-closed parsing of one complete AGY JSON stream.
  Records reported input/output/thinking/cache/total fields **as reported**,
  plus a hashed session fingerprint and observed tool attempts. Advertised
  tools in `init.tools` are not counted as attempted tools. Duplicate JSON
  keys, non-JSON constants and unqualified step types are rejected. Currently
  only the observed `tool` step type is qualified for offline parsing; additional
  types require evidence before acceptance.
- `controller.py ingest`: associates a private request with an
  operator-supplied raw stream and saves the exact request, raw bytes, response
  and receipt in a new private directory. Malformed existing streams and
  attempted tools are quarantined; missing or oversized inputs are rejected
  before capture and must be recorded separately by the operator. A clean receipt is **accepted for review**, not scored.
  Association with the actual dispatched prompt is not cryptographically
  proven. A structurally valid request paired with a clean stream may receive
  a provisional receipt before its full parent chain is verified; role/repair
  preparation is the downstream lineage gate. The controller never edits or
  approves the D4.2 evidence template.
- `roles.py` and `controller.py role`: build separate offline packets for
  workflow IR (assigned policy, exact starter/API and visible tests, never hidden checks) and
  neutral outcome assessment (canonical packet, no arm label). Consume only
  a matching, non-quarantined private receipt, reconstructed from the retained
  request and raw stream, exact response bytes, source kit pins and valid phase.
  First-submission requests must match their source-derived assignment. Later
  requests include private parent directory locators and receipt hashes; before
  downstream role/repair preparation, reconstruct and verify the bounded
  chain back to the initial assignment, including exact review linkage.
  Assessors must be separately authorized and blinded operationally;
  packet layout cannot prove identity, blindness or independence.
- `controller.py repair`: produces an offline participant repair request from the
  same assigned materials, the exact earlier accepted source and a distinct
  accepted IR response. Requires bounded, numbered, structured review findings,
  checks source SHA-256 linkage and distinct observed session fingerprints
  for the participant and reviewer; supports at most two review/repair rounds.
  Empty findings stop repair. Review feedback still requires human leakage review;
  these checks cannot detect every hidden-test hint.
- `audit.py`: detects repeated hashed AGY session IDs and rejects
  quarantined/invalid-phase receipts and duplicate participant/IR rounds.
  It is a receipt-level diagnostic, not a complete chain, schedule or assessor
  reconciliation. Distinct session IDs alone do not prove
  independent assessors or separated agent memories.
- `supervisor.py` and `process_probe.py`: bounded **local synthetic**
  process supervision and Windows tree-termination check. They are not
  an AGY dispatcher; a successful local kill does not prove provider-side
  cancellation or the absence of background work. Output-size handling
  is post-run detection, not a hard filesystem byte quota.

## Safe offline exercise

Use PowerShell from the repository root. Choose **fresh directories outside
the repository**; keep the entire draft, its allocation key, raw streams
and generated private request/assessment files under controller custody.

```powershell
python -m unittest discover -s research/evaluations/d4-3b -v
python -m unittest discover -s research/evaluations/d4-2 -v

$draft = Join-Path $HOME ("CSPE-D4-draft-" + (Get-Date -Format "yyyyMMdd-HHmmss"))
python research/evaluations/d4-2/pilot.py prepare $draft --seed 4129 --profile agent-reduced

$runId = (Get-Content (Join-Path $draft "allocation-key.json") -Raw |
    ConvertFrom-Json | Select-Object -First 1).run_id
$request = Join-Path $HOME ("CSPE-D4-request-" + (Get-Date -Format "yyyyMMdd-HHmmss"))
python research/evaluations/d4-3b/controller.py prepare $draft $runId $request
```

This seed is only a **synthetic draft**; it is not approved as the live seed.
The emitted `private-request.json` contains the complete participant
prompt: do not publish it or supply the draft root to any participant.
Use only controller-owned, access-restricted directories and prevent concurrent
modification. Directory creation mode is not a Windows ACL guarantee. The
offline v2 receipt format requires the retained request and raw stream; v1
synthetic receipts are not compatible. Keep parent receipt folders at their
original private locations until evaluation is complete; paths occur only in
private controller metadata, not the participant/reviewer prompt. Hashes
detect inconsistent files, not
a coordinated rewrite of all evidence by a privileged operator.

Only after independently authorized activity exists, the operator can
capture an AGY `--output-format stream-json` transcript separately and
run `controller.py ingest <private-request.json> <raw.jsonl> <new-output>`.
For implementation submissions only, `controller.py role <draft> <run-id>
workflow_review <private-receipt-dir> <new-output>` prepares a distinct
IR request. For either track, `outcome_assessment` prepares the neutral assessor
packet. Never send an assessor packet or hidden check to an implementer.
For a correction round, `controller.py repair <draft> <run-id>
<participant-receipt-dir> <review-receipt-dir> <new-output>` creates a
separate participant-only request after verified feedback. Before making
independence claims, compare actual receipts with
`audit.py <receipt.json> [<receipt.json> ...]`.

No code in this PR starts `agy`, consumes the Google subscription, invokes
a dynamic API, or executes participant output. The original human phase
still needs independent consent and recruitment approval.

## Admission boundary and limitations

The owner-provided tests established one restricted `read_file` denial,
not complete tool containment. Many tools remained advertised; network,
MCP, browser, shell and filesystem restrictions require independent checks.
Hard pre-dispatch tool limits remain unverified. `--print-timeout` and
local `taskkill` are not proofs of remote cancellation. No new scored
allocation, review or hidden-test evaluation may be launched under this PR.

To conduct the initial 9+9 feasibility pilot, the owner must separately
approve a frozen configuration and resource limits, secure per-role
execution, verified cancellation and billing attribution, and independent
reviewers/assessors. Capture all first submissions, IR/repair rounds,
failures, deviations and missing metering without selective reruns.
Generated Python may be **inspected as text** now, but must not be executed
on the ordinary host; executable checks require a qualified isolation
boundary and human approval.

For reproducibility, GitHub Actions runs the dependency-free D4.2/D4.3
tests on standard Linux and Windows runners without model access.
