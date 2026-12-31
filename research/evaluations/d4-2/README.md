# D4.2 public pilot kit — revised D4.3 preflight (not live-admitted)

Original MIT-licensed synthetic adaptation of C02, C03 and C06 from the D1 corpus.
Issue [#21](https://github.com/ziggkaizen/cspe-specification/issues/21).
Use the [D4.1 protocol](../d4-1-evaluation-protocol.md) as authority for the
experiment. Case revisions remain draft for live execution; see [D4.3 admission/preflight](../d4-3-admission-preflight.md) for independent re-review and remaining gates. No data here are real results.

## Prepare and verify locally

Python 3.12+, no runtime dependencies or provider access. From repository root:

```powershell
python research/evaluations/d4-2/pilot.py check
python -m unittest discover -s research/evaluations/d4-2 -v
python research/evaluations/d4-2/pilot.py prepare "$HOME\cspe-pilot-draft" --seed 4129 --profile agent-reduced
python research/evaluations/d4-2/pilot.py validate "$HOME\cspe-pilot-draft\evidence-draft.json" "$HOME\cspe-pilot-draft\manifest.json"
```

Choose a new output directory outside the repository; no overwrite.
Seed 4129 is a reproducible **dry-run** choice, not a future allocation seed.
The reduced profile exports 18 allocations (9 interpretation + 9 implementation);
no human allocations. The original 54-allocation full profile remains a synthetic regression option.
The manifest checks the actual D2-C1, D4.1, D1 and parser/validator Git blob
pins; hashes the kit files; records exact current-candidate validation hashes
for A and the practice case. LF checkout pins keep source bytes stable.

- `cases.json`: one draft case authority per revision (canonical proposition
  IDs and severity, common context, three stimuli, crosswalk, scored prompts
  and reasons, and concrete implementation checks). Common context restricts
  the experimental API and scope, not the historical contract or language.
  A reuses D2.1/D2.2 bodies under explicit current-candidate selection;
  B is polished conventional prose; C uses local controlled prose.
- `orientation.json`: common practice instructions and arm-specific guides.
  The separate practice case has identical meaning and feedback in all arms.
  Practice examples are not scored. A receives the neutral self-contained CSPE
  guide, not the full candidate document containing case-specific examples.
- `starter.py`: identical pure Boolean policy-check API and pre-existing
  API version regression; participant must implement evaluate. Starter tests
  include a common visible example; other checks are assessor-only in the
  exported bundle. No full application runtime, side-effect or concurrency proof.
- `oracle.py`: two independently shaped (not independently authored)
  reference algorithms per case, explicit expected vectors and deliberately
  wrong variants. A reviewer must also inspect actual implementation,
  nonmutation and complete intent; passing tests is insufficient.
- `pilot.py`: deterministic packing and minimal synthetic evidence validation;
  `test_pilot.py` executes a dependency-free dry-run regression suite.

Controller-only artifacts: manifest, allocation key, initial bundle hashes, evidence file, all
participant, workflow-reviewer and assessor directories. Give a participant only the one
assigned directory; never give the whole kit, allocation key, other arm,
or public repository access in an experimental session. Files include
practice feedback, not the scored answers. For IR, use the per-run reviewer packet and give the starter/API, visible test file and submitted patch only. A different
session reviews without hidden checks or other run outputs. Give outcome
assessors the neutral per-run assessor file and independently redacted
answer/patch plus evidence; no arm key or implementation session metadata.
Check for accidental unblinding manually. The public pilot cannot
guarantee absence of previous exposure or access to published answers.
Do not use public pilot tasks as prospective held-out evidence.

## Record workflow and limits

The exported synthetic template holds protocol, case and config records,
allocations for the selected profile, phase events, submissions, assessments,
findings and deviations. Full explanations and scenario questions are scored
separately; the scorer uses the complete reason rubric, not literal wording.
Test records are fabricated, not empirical. Assign round 0 to first
submission, 1 and 2 to review/repair, and monotonically increasing
sequence per run. Each completed initial/interpretation/repair phase must link to a submission;
failed terminal phases cannot count an earlier patch as final success. Link
submission hash to completed phase output;
independent potential assessment judgments are per question or proposition,
two distinct assessor IDs plus a third adjudicator on disagreement.
Use SHA-256, UTC timestamps, explicit status and missing reason. Meter
disjoint token categories (exclude cached input from uncached input;
do not add a total including reasoning to separately reported reasoning).
Currency units and cost basis explicit. No unreported token values
may be treated as zeros. Template checker verifies current file hashes,
allocations, references, phase sequence, round limits, time arithmetic,
status, usage units and missingness, basic scoring agreement and
reconstructible assigned denominators. Summary is a synthetic accounting
check, not final D4 statistics: equal-case/participant aggregate analysis,
confidence intervals, review labor, full resource accounting, consent-aware
withdrawal, actual session orchestration, administrative retries and
artifact custody require approved D4.3 instrumentation and human checks.
No authorization or attempt is made to contact providers or recruit people.

## Admission and owner handoff

Before any scored allocation:

1. A distinct semantic reviewer reconciles every proposition and alternative
   interpretation with each variant and scope, and records approvals against
   exact hashes. In particular, C06 follows D1 P3 and D2.2 (recipient
   immutable, receipt present); D1 introductory wording could be read to
   include immutable receipt content. The owner approved receipt presence only
   and recipient identity immutability on 2026-12-31 (issue #23).
   Verify C02 allowed choices' closed local scope and C03's local decision,
   not actual delete operation; no added or omitted normative facts.
2. A different test/rubric reviewer checks each question, expected reason,
   severity, hidden vectors, legitimate alternative algorithms, mutation
   coverage and actual API against the canonical case. Check consent,
   training equivalence, no answer leak and synthetic-only dry run. Review
   all corrections and exclusions; no same-author approval substituted.
3. Approve pilot budget, configuration, recruitment, consent/retention,
   clarification log, and freeze hashes, assignment seed, review/assessment
   roles and run-record version. This tool deliberately only accepts draft
   synthetic evidence, not authenticated actual approval; freeze live
   instrumentation after review in D4.3. No experiment is authorized by
   merge of this PR alone.
4. Prospective fixture custodian (separately authorized) authors genuinely
   new cases after this protocol, independently reviews variants and checks,
   then stores all contents, answers and tests in access-controlled offline
   storage or private repository inaccessible to participants/agents.
   Record each exact revision, internal SHA-256, case family, rights,
   freeze timestamp and independent approvals; publish only safe
   hash commitments, not content, answer keys, storage path or identity.
   Reconcile commitments when rights-cleared evidence is released. No private
   storage or custodian is authorized here; no prospective case or manifest
   was created, and prospective evaluation remains blocked until that work.

The original D4.2 dry run was same-author verification. D4.3 independently
re-reviewed revised stimulus/rubric and synthetic preflight artifacts, but this
is still not live-run admission, evaluation completion or a language release.
