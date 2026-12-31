# D4.1 — Human and agent evaluation protocol

**Status:** Proposed for maintainer approval; no participants recruited, runs executed,
or efficacy established. Issue [#19](https://github.com/ziggkaizen/cspe-specification/issues/19).
Baseline main `d952a1be91dccc6ec8ac9763e48e3f122fdc1b91`;
D2-C1 blob `b56a33a0e7ac271b09d357afacd98df7e43c85cc`;
representation d3-ast-1. See [research sources](../sources/d4-evaluation-source-register.md)
and [D3.4 audit](d3-4-verification.md).

## 1. Question and claims

Does the *same intended software requirement*, expressed in CSPE, reduce
the cost of correct shared interpretation relative to strong prose
alternatives? Primary outcomes are correct human interpretation and correct
first-submission agent implementation. Agent interpretation is a separate
diagnostic outcome. Independent-review findings, corrections, final
correctness, time, tokens and cost matter across the whole workflow.

Hypotheses, not requirements on the data: CSPE improves or preserves
interpretation and first-submission correctness, reduces material
review findings and rework, and may reduce total cost. It may instead
increase learning, authoring or reasoning effort. Report negative findings.
Do not infer correctness from parser acceptance, token length, test count,
subjective preference or final green tests. D4 does not certify a language,
model, agent harness or arbitrary software behavior.

## 2. Experimental unit and authority

A case is one revision of an original synthetic contract with an explicit
scope, glossary, numbered material propositions, actor/identity/modality/
conditions, boundary examples and permitted variation. This is the single
authority for intended meaning during the experiment. The case record
pins its bytes and approvals; three stimuli and scoring evidence are
derived views, not competing authorities. No participant sees the
canonical propositions, answer key or other arms during a task.

| Arm | Form |
| --- | --- |
| A | CSPE D2-C1 structural source plus required human-readable domain glossary/context and clearly identified external conditions. |
| B | Concise conventional professional software requirements; natural Markdown structure, explicit conditions and obligations, no intentional ambiguity or filler. |
| C | Controlled prose: consistent actor/action/affected object, one material assertion per sentence where practical, explicit references, scope and logical connectives, defined terms and unhidden exceptions. No CSPE grammar requirement. This is a local experimental baseline, not certified ASD-STE100, ACE or another standard. |

Same domain vocabulary, identifiers, scope, non-language background,
interface contract, relevant examples and clarification answers. Shared
context is delivered identically; none of the arms gets extra implementation
guidance, test hints, diagrams, examples or facts. Differences in wording,
structure, required language-specific instruction and length are the
intervention. Optimize all three forms for clarity, not equal length or
an artificially weak prose baseline. No implicit precedence, removed
conditions, extra obligations, or invented semantics to make a case fit.
Training material may differ by notation but use the same separate
practice scenarios, duration cap and facts. Include its cost.

### Admission gate (before allocation)

1. Case author and a distinct semantic reviewer map every canonical
   proposition to each variant and back; compare permitted and forbidden
   observations, including empty domains, exact identity, negation,
   permission versus obligation, and boundary behavior when applicable.
   Review extra as well as omitted propositions, ambiguity and unresolved
   glossary/scope. Record reviewer identity/role, mapping, finding and approval.
2. Independently check the exact CSPE body with the pinned validator; retain
   input hash and result. Structural validity is only a prerequisite.
3. A different test/rubric reviewer checks questions, intended answers,
   hidden tests and reference alternatives against the canonical contract.
   Verify discriminators against plausible wrong solutions and at least
   one materially different allowed implementation where feasible;
   no exact-patch, arbitrary algorithm or private implementation demands.
4. Resolve disagreements with the case authority before freezing. If an
   unresolved or unsupported construct prevents equivalent treatment,
   record exclusion and reason; do not omit the proposition. A required
   external definition that simply supplies identical domain facts is
   permitted; prose carrying unsupported normative requirements is a
   separate hybrid exploratory arm, not evidence for pure CSPE coverage.
5. Freeze canonical revision, stimuli, shared glossary, training, tasks,
   questions, independent acceptance tests, severity rubric, environment,
   budgets, assignment and analysis plan. Save hashes before any scored run.
   Corrections require a new revision and documented rerun decision; never
   silently adjust the oracle to fit a submitted answer.

For a real adoption, the owner would select one versioned authoritative
specification and derive human/agent views with provenance, not maintain
two independently editable specifications. The experimental canonical
contract is a neutral control, not a proposal to maintain permanent
duplicate MFP requirements. D4 does not decide whether a generated view
can safely replace the original.

## 3. Corpus and isolation

Use the [D1 synthetic corpus](../corpus/d1-reference-corpus.md) for
development/pilot only. D3.4's 10 structurally accepted bodies and six
grouping proposals are not approved equivalent stimuli. Independently
review individual cases; keep historic bytes. C05, C13, C14, C15, C18 and
C19 were not exercised in D2. Explicitly track unsupported, partial or
evidence-dependent propositions, including actual atomicity, durability,
time evidence and authority. Do not represent a hybrid as a pure CSPE win.

Initial pilot candidates (subject to the admission gate): C02 (nested
quantification/identity), C03 (permission/negative condition), C06
(lifecycle/state). Use C11 as reserve only before freeze if a case cannot
be admitted; publish exclusion. Select a separate simple practice case
not in the scored set. Build small original executable tasks with common
starter repository/API and clean regression tests, no private MFP data.

For confirmatory evaluation, create genuinely new synthetic contracts
after this protocol; target variation across the D1 semantic families,
not just renamings. Record creation date, relation to prior examples,
distribution of complexity/unsupported families, and original licensing.
Keep prospective cases, equivalent variants, answer keys and hidden tests
in access-controlled offline storage or private repository not reachable
by participants/agents, before runs. Publish a timestamped hash manifest
and protocol (no content leak); reveal rights-cleared contents after the
evaluation and consent review. Do not use already public CSPE examples
as evidence of held-out generalization. Record known exposure; training
data access is not guaranteed, so contamination cannot be ruled out.

## 4. Human comprehension

Recruit consenting English-reading software stakeholders/developers,
record relevant programming, domain, notation and English experience in
coarse self-reported bands. Include a mix when recruitment permits;
do not claim representativeness. Do not involve minors for the pilot.
Participation is optional; users may stop without penalty. No agent
assistance. Permit the same reference/tutorial access, environment and
questions to the facilitator for each arm. Record clarification requests;
use the frozen common answer log. An unanswered question remains
unanswered, not correct. Use a neutral facilitator and instructions that
do not reveal a preferred result.

Pilot: six adults, three cases, three arms, one case per arm for each
participant, no repeated case for a participant. Proposed assignment:
randomly assign participants to the six rows using a documented seed;
case numbers 1, 2, 3 refer to admitted cases in frozen order. Each cell
is case/arm.

| Row | Period 1 | Period 2 | Period 3 |
| --- | --- | --- | --- |
| H1 | 1/A | 2/C | 3/B |
| H2 | 2/B | 3/A | 1/C |
| H3 | 3/C | 1/B | 2/A |
| H4 | 3/B | 2/C | 1/A |
| H5 | 1/C | 3/A | 2/B |
| H6 | 2/A | 1/B | 3/C |

Each case/arm pair is seen twice; case and arm each occur twice per
period. Both arm and case orders cover all six permutations. Do not
show the answer key, prior answers or feedback until all three tasks
finish. Allow equal breaks; rotate the order of orientation with the
assigned arms; record carryover/familiarity as a limitation. Pilot cap:
up to 10 minutes orientation per arm and 15 minutes per case including
reading, clarification and answering. A participant may decline/skip.
No replacement after inspecting their performance; freeze and disclose
any recruitment shortfall.

All arms receive the same neutral questions: classify a concrete
observation as required, permitted but not required, forbidden or
not determined within the case scope (use a smaller response set when
appropriate and frozen); explain which condition, identity or boundary
determines the result; include positive, near-valid negative and
out-of-scope/unknown scenarios. Use neutral tables or event traces
where appropriate (E01/E02), no syntax requiring CSPE familiarity in the
question. Require correct class and material reason, not exact wording.
Include free explanation of the complete obligation/constraint for
each material proposition. Optional self-rated confidence, clarity
and preference are secondary measures, not accuracy.

## 5. Agent experiments

Freeze exact model/provider identifier or reported snapshot, harness
version, reasoning/configuration, tool policy, quotas, system prompts,
environment and OS, starter revision and budget. If provider cannot pin
the model, record the identifier, timestamp and drift risk. Run the
same configuration and resources in every arm. Randomize order within
case/configuration/repeat blocks, interleave arms temporally (E03),
log seed and realized assignments. Use a fresh isolated checkout/context
for every run; no shared memory, prior conversation, cross-arm outputs,
network lookup of solutions or hidden oracle access. Permit the same
public reference materials and common tool capabilities. The language
guide is notation-specific, recorded and costed; parser feedback is
not part of the primary language-only trial. A later separately
labelled workflow trial may add the validator to A and suitable review
aids to B/C, with full costs recorded. Do not conflate these contrasts.

### 5.1 Interpretation track

Use the same frozen questions and scoring rubric as the human tasks,
in separate fresh runs, with no implementation or oracle feedback.
Each run produces one structured neutral answer sheet with reasons,
not generated CSPE as an answer to be graded by a parser. Save the
first response before scoring. Cap each run at five minutes, a frozen
common output/compute allowance, and no exchanges except the predeclared
clarification path.

### 5.2 Implementation and independent review track

Each run starts with one fresh, identical starter task base, its single
assigned stimulus and common context. Do not inject the interpretation
track answers. Agent may implement and run the visible common tests
and ask questions from the identical clarification channel. The
implementer receives no hidden tests, canonical propositions or other
arm output. Freeze the first submitted patch before review; a failure
to submit within budget is retained.

Use two distinct roles:
- **Workflow Independent Review (IR):** a separate agent session or
  independent human reviewer receives the assigned stimulus and submitted
  patch, not the oracle or implementer reasoning. Pin same reviewer
  configuration and review rubric across arms. Reviewer checks actual
  implementation, tests, unsupported assumptions and issue fulfillment,
  returns numbered actionable findings with evidence. The reviewer
  necessarily sees the notation; do not describe this phase as blind.
- **Outcome assessment:** separate assessors receive anonymous run ID,
  neutral canonical case/rubric, patch, test evidence and normalized
  answer sheet or finding. Hide arm, provider, session and author where
  practical; remove metadata without changing semantics. Record detected
  unblinding. They verify actual implementation and judge whether findings
  are material, duplicated, missed or false positives. No hidden-test
  feedback or canonical answer is sent to the implementer.

Apply frozen hidden behavior/negative boundary tests, baseline regression
tests and direct source inspection. Check an allowed alternate solution
where feasible; assess contract violations even when tests pass.
Retain first-submission results before review and repair. For each
repair, use the same permitted review feedback route, not assessor
judgments or hidden tests. Preserve every patch and review result. At
most two correction rounds (one IR and one repair per round), with
early stop only if IR returns no actionable findings, budget is
exhausted or safety/infra stop; assess terminal patch regardless.
Zero findings from IR is not proof of correctness. A budget failure
or unresolved violation is not a pass.

### 5.3 Pilot resource envelope

One agent/harness configuration, three admitted cases x three arms x
two independent repeats = 18 interpretation runs and 18 implementation
workflows. Up to 36 review/repair rounds in total (each one review plus
optional repair). No claim of model breadth or statistical power.

Wall-clock caps: interpretation 5 min/run; initial implementation
20 min; each IR 5 min and each repair 10 min (50 min total per
implementation workflow). The scheduled agent phase ceilings sum to
990 minutes (16.5 hours if run sequentially), excluding setup,
assessment, waiting outside phase budgets and any approved administrative
rerun. Human task/orientation ceilings sum to 450 participant-minutes
(7.5 hours total, excluding consent, breaks and assessment). These are
ceilings, not expected effort or a spending authorization. Before
execution, owner approves a common
per-phase input/output/compute allowance, maximum tool calls, human
assessor time, provider spend and total budget. Freeze those exact
values; aggregate cap must cover the approved schedule or reduce
the balanced design before collection. No extra paid runs or hidden
quota usage without approval. A budget or configuration change after
starting creates a separate stratum/revision, not a silent restart.
If a complete balanced pilot is infeasible, perform a labelled
dry run only and report it as such. No selective best-of-N.

## 6. Scoring and measures

Use a frozen proposition/scenario matrix: each required question/atom
has an expected class, necessary reason, proposition link, expected
behavior and severity. Include explicit additional false assertions/
actions as separately adjudicated findings (not unbounded score
denominators). Two assessors independently score all pilot submissions
and answer sheets before comparing results. Record agreement counts
and percentage by category; adjudicate disagreement with a distinct
case authority or third assessor who sees the evidence and not the
arm where practical. If independent capacity is unavailable, label
same-author/one-assessor evidence exploratory, not an independent pass.
For the confirmatory study freeze reviewer sampling or full double
scoring and agreement rules first.

Severity set pre-run by impact of the violated requirement: **critical**
permits a forbidden material outcome, violates an explicit safety/
integrity/authority invariant, or renders a required core workflow
incorrect; **material** affects an ordinary requirement or correctness
without that critical impact; **minor** is non-semantic polish.
Classify impact per proposition before runs; adjudicate unexpected
violations with written reasons. Deduplicate by root requirement/cause
per submission and preserve each supporting occurrence. Apply the same
rubric to all arms.

| Metric | Definition and denominator |
| --- | --- |
| Human primary | Correct proposition/scenario judgments with required reason / frozen required judgments per assigned case; missing, wrong, unsupported and incomplete reason score 0 in intention-to-evaluate analysis. Aggregate equal weight per participant-case, then per arm. |
| Human strict pass | All required judgments correct, no material extra interpretation; passing assigned cases / all assigned cases. |
| Agent interpretation | Same comprehension metric and strict pass per assigned run (not pooled with human results). |
| Agent primary | First-submission strict correctness: all required behavior/propositions satisfied, hidden checks and baseline regressions pass, no critical/material extra behavior or unresolved material finding; numerator correct submissions / all assigned implementation runs. No submission, task timeout or unassessable run is not a primary success. |
| Agent final | Same strict criterion after permitted correction rounds / all assigned runs. Report unresolved critical/material violations and corrected/introduced regressions separately. |
| Critical error | Assigned cases/runs with at least one observed critical misinterpretation or violation / assigned cases/runs; report unassessable separately, never imply they are error-free. |
| Review quality and rework | Unique adjudicated material/critical findings per assigned workflow, missed first-submission defects, false positives and review rounds attempted; report count distribution, corrected fraction (unique first defects corrected / identified first defects), remaining and newly introduced defects, actual repair time/tokens. No-review workflows flagged missing, not zero-finding clean runs. |
| Time | Actual active human/agent/reviewer minutes by phase; elapsed wall time including waiting, retries and corrections, recorded separately from summed labor time. Timeouts retain time spent. Report first-attempt and entire workflow, per assigned workflow and successful workflows separately. |
| Tokens/cost | Provider-reported units by call/category (input, cached input, output, separately reported reasoning and tool usage), no double-count when totals include a category; distinguish observed counts, estimates and unavailable. Record billed cost and currency if available; compute estimates only from pinned applicable prices/units. Report calls, context replays, guide, shared context, all tool traffic insofar as metered, failed calls/retries, IR, repair and outcome assessment. |
| Authoring/maintenance | Record per arm time, tokens and cost to author, independently verify equivalence, fix and prepare guides/tooling; common case/oracle preparation reported separately. Report one-time and recurrent cost, and explicit amortization at 1, 10, 100 workflows, not hidden in usage. |
| Perception | Confidence, comprehension difficulty, perceived review effort and preference; descriptive and separate from accuracy/cost. |

Raw input byte/word counts and tokenized stimulus sizes are diagnostic,
not total token savings. Aggregate reported metered tokens at
comparable configuration, also report categories and missingness.
If provider-internal context or reasoning usage is unobservable, label
partial count; no fabricated zeros or universal cross-tokenizer ratio.
Total workflow resource report includes common costs once, arm-specific
authoring/training, execution, review/repair and measurement overhead
separately (evaluation-only scoring is not deployment overhead). Sum
actual wall times from workflow timestamps; parallel labor is not wall
time. Report distributions, not just means of successful runs.
Human orientation costs reported once and sensitivity by usage count.

## 7. Analysis, failure handling and gate

Freeze analysis before observing scored results. Pilot is feasibility/
instrument calibration; no significance or adoption threshold inferred
from six people or 18 workflows. Provide per-case/arm denominators,
completion and exclusions; report raw counts, proportions, absolute
point differences A-B and A-C, and distributions/paired block
differences for time, tokens, findings and costs. Equal weight per
case/configuration across arms in the agent comparison, not number
of questions/tests or provider calls. Human repeated measures are not
independent individuals; use participant and case as clustered/blocking
units. Agent repeated runs are not independent tasks. Do not pool
human/agent outcomes or models. Expose case-by-case losses and critical
errors, including any difference between first and final correctness.

Log elapsed time and consumed resources for all attempts. Distinguish
task failure (incorrect/incomplete/timeout/refusal), infrastructure
failure (provider outage, invalid immutable environment), participant
withdrawal and missing telemetry. Primary assigned denominator includes
non-completion as non-success, with complete-case sensitivity including
only assessable submissions, and counts by reason. Respect consent:
withdrawn data are removed; report aggregate withdrawal/allocation
counts only where permitted, do not impute withdrawn responses.
For a human with withdrawn data, assigned-case denominator includes only
allocations that may lawfully/ethically be retained as anonymous counts;
disclose both allocation and retained denominator if allowed, otherwise
report missingness without reconstructing withdrawn data. No per-arm
selective retries. Predeclare one administrative rerun for proven
infrastructure-only interruption per affected block, before seeing
scores, with the original failures and cost retained. Otherwise retain
failure; present repaired-block sensitivity separately, never overwrite
the assigned first attempts. Stop compromised/leaked cases before
unblinding, record the integrity incident and do not reuse as held-out.
No stopping because interim results look favorable.

**Pilot gate:** proceed only after independently approved/admitted
stimuli and oracle, preserved isolation, all scheduled allocations
accounted for, evidence IDs link all phases, no unresolved scorer or
test ambiguity, denominators reconstructible and resource feasibility
confirmed. Results may be unfavorable; that's not an instrument
failure. Record protocol amendments and rerun a calibration block
if instrumentation changes; don't treat pilot results as confirmation.

**Prospective gate:** after pilot, before opening held-out cases or
scores, owner and independent methods reviewer freeze budget, target
population, case diversity, sample size rationale using relevant
pilot variation (not an unadjusted selected treatment effect), candidate
minimum practical improvement and acceptable non-inferiority margins
on both primary outcomes, critical-error tolerance (no unresolved
critical semantic regression accepted for the evaluated subset),
multiplicity/interval method, cluster-aware analysis and stopping rule.
No invented numeric benefit or margin in this design-only issue.
If no adequate sample/independent capacity can be funded, report bounded
descriptive evidence with uncertainty; do not call it confirmation.

**D4 exit recommendation rule:** no R1 efficacy readiness without
reviewed meanings, sufficient independently assessed evidence for
both user populations and comparison arms, no unresolved material
semantic/test ambiguity and no unexplained critical regression.
Review adequacy against frozen criteria, scope/unsupported cases,
cost/accuracy trade-offs and confidence intervals or descriptive
limitations. If neither comparison demonstrates a defensible advantage,
publish the null/negative result; prioritize simplification/revision
or explicitly limit any release rationale to demonstrated structural
properties without performance claims. Owner decides R1 separately;
evaluate skills/harness compatibility independently in I1.

## 8. Run-record contract and publication

Use append-only evidence stored separately from candidate authority.
JSON/JSONL records or equivalent flat tables are sufficient; do not
build a new orchestration platform for the pilot. D4.2 implements
minimal artifacts with the following required fields; no actual records
are included in D4.1.

| Record and unique key | Required fields |
| --- | --- |
| protocol (protocol_id, revision) | governing repo commit, candidate blob, protocol/source hashes, freeze date, scope, budgets, assignment seed/algorithm, scoring/analysis revision, owner approval and reviewer role |
| case (case_id, revision) | origin/licensing, canonical hash, proposition IDs and rubric, common context/glossary hash, arm stimulus hashes, equivalence mapping/approvals, validation result hash, practice/pilot/held-out classification, hidden question/test/alternate implementation hashes, exclusion reason if any |
| allocation (run_id) | protocol/case revision, track, arm, pseudonymous participant or agent config ID, repeat/block/period, schedule and status; keep arm key restricted from assessors |
| configuration (config_id) | model/provider identity/versions, harness, tool policy, settings/seed availability, environment, OS, starter tree hash, prompt/guide hashes, budget IDs, access/isolation checks |
| event (run_id, phase, attempt_id, sequence) | start/end/elapsed/active times, input/output artifact hashes, status/reason, visible check evidence, usage categories with units/source/missingness and cost basis; parent attempt and retry flag |
| submission (run_id, round) | immutable answer or patch hash, first/repair, starter ID, submitted timestamp, completion status and artifact locator |
| assessment (run_id, round, assessor_id) | blinded state, rubric version, per-question/proposition class and reason judgment, test disposition/evidence hashes, unique finding IDs/severity/cause, verdict, disagreement and adjudication link |
| finding (run_id, round, finding_id) | workflow reviewer or outcome assessor role, affected proposition, severity, evidence/patch location, adjudicated disposition (valid/duplicate/false-positive/missed), linked correction or remaining defect |
| integrity/deviation (event_id) | affected allocations, prior/new revisions, reason, when discovered relative to scores, disposition and approver |

Use UTC timestamps, byte hashes (SHA-256; full Git object IDs for Git),
stable IDs, explicit unknown/null with reason, original units and
append-only supersession (never overwrite original result). Validate
unique IDs, foreign keys, complete allocations, frozen hashes, phase/
round ordering and nonnegative measured units; reconstruct each
denominator and phase sum. Keep raw answer/patch and original evidence
for independent review, not an untraceable summary.

For humans obtain informed consent for study, storage, withdrawal and
separate publication; collect minimal pseudonymous data, keep identity
key outside the repo, define retention/deletion before recruitment.
Publish aggregate anonymized evidence and only consented/redacted
individual evidence with rights clearance. No personal data, private
MFP content, secrets, raw provider credentials or nonconsensual
transcripts in a public repo. Keep restricted evidence access documented;
publish redacted hashes/metadata only where safe. No paid external
data or account creation assumed. Report impossibility of full
reproduction from restricted data transparently.

## 9. Staged delivery

| Deliverable | Exit/handoff |
| --- | --- |
| D4.1 (this issue) | Review protocol, staged budgets and gate; no participant data/results. |
| D4.2 — Evaluation fixtures and instrumentation | Original pilot cases and equivalent arms, independent admission/scoring review, hidden tests and neutral tasks, pinned schedule, minimal run-record/check and dry run. Separately prepare untouched prospective manifest under access controls. |
| D4.3 — Pilot | Owner approves resource ceiling and recruitment/consent; execute balanced pilot; calibrate instruments, publish feasibility/negative findings and deviations, then freeze prospective analysis and thresholds. |
| D4.4 — Prospective evaluation and decision | Execute only after prior gate, independently assess outcomes and analyze uncertainty/limitations; publish approved evidence, recommend revise, limit or proceed toward R1. |

### D4.1 issue traceability

Issue #19: research register E01–E08; comparable arms and semantic gate
sections 2–3; human/agent controls and review sections 4–5; outcome
denominators, budget and decisions sections 5–7; authority, records,
consent and downstream responsibilities sections 2, 8–9.
All planned parameters are proposals; sample sizes are feasibility
choices, and provider budgets, prospective thresholds, participants and
independent reviewers need explicit later approval. No runtime grammar,
candidate, historical case or validator change. No data collection,
experimental execution or independent review claimed.
