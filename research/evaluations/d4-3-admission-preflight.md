# D4.3a — Pilot admission and execution preflight

**Status:** Independent semantic/rubric review of revised public pilot materials
and synthetic preflight passed. **Live execution remains blocked.**
Issue [#23](https://github.com/ziggkaizen/cspe-specification/issues/23).
Baseline merged main `b3b2ce3c52709cf2995427baad1b68344e7a603f`.
D4.1 remains the experimental protocol; D4.2 revision history is preserved
in Git. No participant recruited, no scored provider run, no measured effect.

## 1. Owner decisions

On 2026-12-31 in the project conversation (recorded in issue #23):

- C06: preserve exact recipient identity after entry to Sent and require
  receipt presence at every Sent boundary; receipt-content immutability is
  not included. This resolves the D1 wording ambiguity consistently with P3
  and D2.2. No change to historical D1 or D2-C1 authority.
- Two distinct agents for independent semantic and test/rubric admission
  review. These reviewers are separate sessions, not independent humans or
  different model families; their approvals are bounded to the artifacts
  and do not authorize scored runs.
- Reduced first pilot: 9 agent interpretation + 9 agent implementation
  allocations, one repeat per case/arm, agent evaluation before the
  later six-person human pilot. This is a calibrated feasibility design,
  not powered confirmation. Do not compare it to an intended two-repeat
  design as though repetitions had been performed.

## 2. Independent review findings and dispositions

Both reviewers inspected the exact original merged artifact bytes, not
merely the earlier green tests, and returned HOLD. The semantic reviewer
traced all 11 canonical propositions to A/B/C and independently checked
structural validity. The rubric reviewer constructed wrong implementations
which survived the original vectors and inspected actual generated packets
and record handling. The author corrected the following in revision
`pilot-r2-draft`, then both reviewers independently rechecked final bytes.

| ID | Finding | Correction and re-review |
| --- | --- | --- |
| S01 | C06 Q07 confuses no obligation with unknown actual future occurrence. | Split admissibility from prediction; distinguish permitted vs not determined. PASS. |
| S02/R03 | No complete free explanations per proposition; limited unknown cases. | Add 11 free-explanation prompts and full reason criteria, plus unknown scenarios for C02/C03 and C06 actual future. Final two prompt/criterion alignments explicitly ask C03 API effect and C06 progress. PASS. |
| S03 | C02 positive examples described insufficient observations to classify a whole collection. | Supply complete positive collections; common scenario completeness instruction. PASS. |
| R01 (critical) | Full D2-C1 document in A packet exposed the actual C03 policy as an illustrative example absent from other arms. | Remove full candidate from participant packets; supply a neutral self-contained, pinned notation guide, no scored example. Confirm no notation.md in generated packs. PASS. |
| R02 | Incorrect implementations passed every original vector: case-insensitive C02 IDs, non-Sent field restrictions and forbidden unchanged Ready in C06. | Add case/exact Unicode/empty ID, pre-Sent values and stutters, complete adjacent-status matrix, exact recipient distinctions, and corresponding mutants. Independently reproduced three prior survivors, now killed by assessor-only vectors. PASS. |
| R04 | Synthetic record checker counted round 0 as final success after an orphan completed repair; actual live provenance not implemented. | Require completed initial/interpretation/repair output to link a submission; failed terminal phases cannot count earlier success as final. Regression rejects orphan repair. PASS for synthetic defect; **live raw-evidence/telemetry/freeze gate remains open**. |

### Reviewed final Git blob identities

| Artifact | Git blob |
| --- | --- |
| cases.json | `71ea4707ef4fbf29db5ad065ce3850dbf56cffa4` |
| orientation.json | `e3275da5a267efa65406e0e0d37b4d098c3b7723` |
| oracle.py | `30738e487b3d48824273f557425cc1b7f31ad650` |
| pilot.py | `f85d19fdee11ffc99d8ae666d5b4401d357e6be3` |
| test_pilot.py | `492ae22e3733c9ac33993af7eed4b3a789746462` |
| unchanged starter.py | `42673c46b9df09f3efbb559cbbedb5b57eb8db4b` |

Original reviewed D4.1: `e49746431cf50ff54be6ef2a2777a308b3f5249e`;
D1: `c3dbf6dda89a10dbd270a616680d8a6e7ad13eb6`; D2-C1:
`b56a33a0e7ac271b09d357afacd98df7e43c85cc`. Original D4.2 cases
`6cfd6194466151152128e78ae55c75783b3484d8`, guide
`56638fba27f78d00a0cecfb67a49cff7c9850898`, oracle
`c05faf439d0794d8aa60aa9d584d58770c03d0bd`, pilot
`543137230c23f228397c5f40dfb7fcb6f28ee78f`, tests
`23be759b66c1d928d869fa99fb006cbb865cf9d1`.

Semantic reviewer: PASS on final case and guide hashes; all 11 propositions,
32 questions (11 free descriptions), all four CSPE bodies structurally valid,
added C02/C06 expectations within scope. Rubric reviewer: PASS on final
reviewed hashes, R01–R03 and synthetic R04 corrected, seven tests run,
five allocation seeds independently checked. Neither claims formal
equivalence, universal coverage, empirical benefit, or live-run admission.
C03 pure Boolean permission API only; assess nonmutation/no actions and
extraneous effects by source inspection, and optional occurrence by
interpretation. Do not score a pretend actual deletion operation.

## 3. Reduced profile and deterministic dry run

`agent-reduced`: one complete block of three arms for each case in each of
two separate tracks. Three distinct cyclic orders chosen using the seed,
random assignment to cases and shuffled blocks, each arm once per period
per track and once per case. Nine interpretation plus nine implementation
allocations, 18 total; no human allocations in this phase. All arms use one
pinned configuration and common context/controls. One repeat per case/arm
means no within-cell estimate of stochastic variation. Retain full profile
only as a legacy synthetic regression; it is not authorized execution.

```powershell
python -m unittest discover -s research/evaluations/d4-2 -v
python research/evaluations/d4-2/pilot.py prepare "$HOME\cspe-agent-pilot-draft" --seed 4129 --profile agent-reduced
python research/evaluations/d4-2/pilot.py validate "$HOME\cspe-agent-pilot-draft\evidence-draft.json" "$HOME\cspe-agent-pilot-draft\manifest.json"
```

All output is synthetic, outside the repository, no model access. The
seed is a documented dry-run choice; select a fresh controller-only seed
at approved freeze. The 18 participant packets, nine workflow-reviewer
packets and 18 neutral assessor packets have separate initial hashes.
Actual agent sessions may see only assigned packet and approved feedback
path. No public-repo lookup/network or hidden oracle access. In particular,
do not reuse these admission reviewers as trial implementers, interpreters
or blind outcome assessors. Reviewers learn the arms and oracle here.

Verification: 53 concrete vectors (50 assessor-only), six reference
algorithms, 106/106 reference-vector comparisons, 24/24 deliberate wrong
variants discriminated by at least one assessor-only vector. Seven automated
test methods passed; D3.4 (6), D3.3 (11), D3.2 (14), D3.1 artifact/schema
check passed on Linux Python 3.12.16. Source pins and draft manifest
reproduced. No native Windows run. The draft record checker intentionally
rejects live approval. A green dry run is not a live custody, provider or
telemetry qualification.

## 4. Proposed resource ceilings — expressly not yet approved

Use an existing local coding harness/account with one exact model/provider,
tool policy and configuration snapshot frozen for all scored agent arms.
Prefer included capacity only (zero additional paid spend); no API
purchase or unapproved quota consumption. Owner chooses actual harness and
model, execution venue and confirms available instrumentation. Independent
outcome assessors may use a separate fixed configuration, identical across
arms. Do not silently substitute another provider when quota is exhausted.

The following is a conservative upper envelope, not expected usage. For
small synthetic tasks use these same limits for each arm and do not tune
after seeing results. Input includes all repeated/cached/context/tool
content counted by the provider; generated includes output and separately
reported reasoning, without double-counting. Tool calls are attempted
calls. Assessment maximum includes third adjudicator only on disputes.
At most 2 workflow IR/repair rounds per implementation, no retries in this
first bounded plan (administrative interruption is recorded as failure;
any rerun requires separate frozen amendment).

| Phase | Max sessions/decisions | Minutes each | Input tokens per phase | Generated tokens per phase | Tool calls per phase |
| --- | ---: | ---: | ---: | ---: | ---: |
| Interpretation | 9 | 5 | 16,000 | 3,000 | 0 |
| Initial implementation | 9 | 20 | 48,000 | 8,000 | 12 |
| Workflow IR | 18 | 5 | 24,000 | 4,000 | 6 |
| Repair | 18 | 10 | 32,000 | 6,000 | 8 |
| Independent outcome assessment/adjudication | 108 | 3 | 12,000 | 2,000 | 3 |

There can be at most 36 submissions (9 interpretation + 9 initial patches +
18 repair patches), 72 first/second assessor decisions and 36 possible
adjudications. Workflow phase ceiling 495 min (8h15), assessment ceiling
324 min (5h24), total 819 min (13h39 sequential). Aggregate maximum
2,880,000 input tokens, 495,000 generated tokens and 684 tool calls
if every assessment uses agent capacity. Human assessor time is counted
instead where humans serve that role. Actual effort may be far smaller;
record observed costs and failures. Initial 18 allocations exclude IR,
repair and assessment effort, which must not be hidden. Setup and
admission work separately recorded; the above is not a new spending
authorization. If the budget is not feasible, amend the balanced design
before runs or use dry-run only.

## 5. Remaining live gates (issue #23 remains open)

1. Owner approves exact provider/model/harness version/settings and resource
   ceilings or a documented balanced change; role IDs for independent
   workflow reviewers, two outcome assessors and adjudicator. Validate
   provider/tool access, session isolation, token and hard tool/time budget
   enforcement on non-scored material. If essential cap/telemetry cannot
   be enforced, no scored execution. Unavailable measured units require
   explicit missing reasons, not a fabricated zero. No provider call here.
2. Prepare an approved live controller/record contract after configuration
   choice: version and freeze exact admitted case, stimulus, guide, starter,
   visible/hidden checks, configuration, seed, schedule and metrics. Verify
   raw artifacts against actual bytes and immutable SHA-256 locators;
   attach first/repair patches, original answer sheets, per-question
   complete-reason judgments, per-proposition/source inspection, individual
   hidden and regression dispositions, numbered findings, assessor
   decisions/adjudication, timestamps, phase usage and budget stop reason.
   Preserve append-only provenance, first failure and all planned
   denominators; stop on leakage or compromised custody. The current
   synthetic checker is not that live controller.
3. Execute agent trial only after explicit authorization; compute casewise
   first and final correctness, material/critical findings, rework,
   missingness and cost/usage without unjustified statistical inference.
   All public pilot stimuli/oracles are known in this repo; contamination
   cannot be excluded. No prospective generalization claim.
4. Human phase later requires six willing adult participants, consent and
   withdrawal/retention arrangements, facilitator, approved practical
   budget and a separately frozen allocation. No recruitment/contact here.
   Prospective D4.4 needs a separately authorized restricted custodian,
   fresh held-out cases and private storage before disclosure of safe
   commitments. Do not publish test content early.

D4.3a delivers corrected/re-reviewed materials and reduced synthetic
preflight, not completed D4.3. No live run, efficacy result, R1 release,
or I1 compatibility approval.
