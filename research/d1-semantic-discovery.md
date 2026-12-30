# D1 semantic discovery — findings and D2 handoff

**Status:** Proposed findings for maintainer review, 2026-12-30.  
**Evidence:** [Source register](sources/d1-source-register.md); [synthetic reference corpus](corpus/d1-reference-corpus.md). This is a reasoned qualitative analysis, not an empirical agent or human study. No syntax, vocabulary count or language version is approved here.

## 1. Design objective

CSPE should reduce the *cost of correct shared interpretation*, including authoring, clarification, implementation and independent review. Token economy is subordinate to preserved meaning. Concise prose is a reasonable baseline, not an inherently inferior alternative.

A semantic distinction is a difference that changes at least one allowed interpretation, obligation, permission, observable result or evidence claim. A candidate primitive is a reusable expression of such a distinction. A semantic family groups related distinctions for discovery; it is not a grammar production, word or independent formal atom. The list below is not yet minimized.

Findings:

1. Meaning is not proportional to word count. A short omission of a quantifier, scope, version, timing boundary or negative effect can allow a materially different implementation (C02, C04, C07, C10, C11, C18).
2. Actor/action/object language improves agency but cannot describe every invariant, relation or mathematical assertion without separate predicate semantics (C02, C06, C11).
3. Distinguish the state of a system, required behavior and true observations about the behavior (C13, C14). Permission is not obligation (C03).
4. Explicit uncertainty and absence of required evidence are not equivalent to a negative fact (C12, C17). A language must not silently default missing authority or scope.
5. A structured block can carry repeated context, but implicit inheritance is safe only if binding and termination are unambiguous (C01, C04, C09).
6. A single authoritative version can serve both readers. Generated representations, tests and summaries can add useful views but may not independently change the intended requirement (C13, C14).

## 2. Candidate semantic inventory

The identifiers below label families for traceability. The examples in the last column are distinctions, not reserved syntax. Case references point to complete reference contracts, whose numbered propositions are the preservation target.

| Family | Distinction that changes meaning | Representative evidence | D2 question |
| --- | --- | --- | --- |
| F01 Reference and identity | Entity, name, type, identifier, binding scope, alias; value equality versus same entity | C02, C04, C12; S01, S02, S03 | Explicit scoped identifiers; when is compact binding safe? |
| F02 Predicates and relations | A fact about a value/state; directed relation; role arguments; negation | C02, C06, C15; S02, S03, S07, S09 | Can simple predicates and argument roles express these without overloaded words? |
| F03 Quantification | All, existence, none, exact/min/max count; domain and nested binding; empty domains | C02, C07, C11, C14, C18; S02, S07 | Define domains and variable scope; distinguish existence from vacuous universality. |
| F04 Logic and conditions | AND, alternatives, NOT; grouping; implication direction; necessary versus sufficient; unknown | C01, C03, C10, C17; S02, S03, S04 | Can humans and agents identify precedence without inference from layout? |
| F05 Normative modality | Required, forbidden, permitted, recommended; scoped exceptions and precedence | C03, C05, C12, C17; S03, S06 | How to represent permission without obligation, exceptions without unintended defaults, and justified deviations? |
| F06 Actor and operation | Explicit performer, affected object, input, result, mutation boundary | C01, C12, C16, C18; S01, S04, S16 | Define action argument roles and observable effects, not just preferred verbs. |
| F07 State and transition | Initial state, permissible change, invariant, previous/next state; terminal state | C06, C07, C16; S07, S08 | Distinguish truth throughout a scope from event response and postcondition. |
| F08 Time and order | Trigger, before/after, while, deadline, interval endpoints, time basis and progress assumption | C01, C05, C09; S04, S05, S08 | Model boolean conditions separately from triggering events and time bounds. |
| F09 Concurrency and atomicity | Interleaving, exclusive ownership, indivisible observable effect, progress/fairness | C07, C08; S08 | Identify atomic boundary and observations; distinguish safety from liveness. |
| F10 Outcome, failure and uncertainty | Success, failure, unknown, partial result, diagnostics, no side effect, retry | C01, C08, C12, C17, C18; S04, S05 | Use explicit outcomes, failure scope and effect constraints; no generic assumed rollback. |
| F11 Quantities and equivalence | Units, bounds, inclusive/exclusive comparison, sequence/set/record equality and multiplicity | C10, C11, C14, C18; S07, S10 | Define exact values and comparison relation independently of typography. |
| F12 Version, persistence and change | Effective revision, allowed combinations, durability boundary, migration, preservation | C04, C08, C13, C16; S08, S12 | Name applicable version and boundary; separate publication, commitment, durability and recovery. |
| F13 Architecture and dependency | Component, interface, directed relation, direct/transitive dependency, hard prerequisite versus preference | C05, C15; S09 | Define levels and relationship meanings; do not infer converse edges or necessary ordering. |
| F14 Authority, provenance and evidence | Authoritative source, approval, pin, scoped observation, claim strength, uncertainty | C05, C11, C13, C14; S05, S06, S07 | Separate governing statements, evidence, examples and derived views; reject unsupported generalization. |
| F15 Information scope | Allowed projection, prohibited disclosure, containment and consent scope | C12, C19; S03, S07 | Test whether F01–F06 and F11 suffice compositionally rather than adding special grammar. |

All families have at least one case discriminator. Families overlap intentionally: e.g. F15 may be a composition rather than a new primitive; F12 may also need no new logic if ordinary state/identity/temporal relations suffice. The inventory does not prove a minimal set or independently define predicates.

## 3. Comparison of readable forms

The following are author-written experimental layouts, not CSPE and not a parser grammar. Each pair aims to preserve the designated corpus propositions. Compactness has not been measured; the structured layout may be longer. Neither form claims superiority. Reviewers should compare against the corpus and look for lost meaning. The labels have ordinary meanings here, not newly reserved language keywords.

### C03 — permissions and logical grouping (P1–P3)

**A: concise conventional prose**

An account may delete a comment exactly when the account is active, has the moderator role and is not suspended. No other rule grants deletion permission. Permission does not require deletion.

**B: explicit structured clauses**

```text
Scope: comment deletion by an account
Permission holds iff ALL conditions hold:
  account active
  account role = moderator
  account not suspended
No other grant under this closed policy.
Permission does not require action.
```

**Challenge:** A compact IF rule alone states sufficiency, not necessarily necessity. Does a reader understand the reverse implication of iff, and does indentation clearly bind all three conditions to permission? Is explicit natural-language "exactly when" more readable? Test the suspended moderator and the permitted no-action outcome.

### C04 — version dispatch (P1–P4)

**A: concise conventional prose**

An import accepts only the envelope/payload version pairs (1,1), (2,1) and (2,2). Decode the envelope by its own version. Decode payload 1 amounts as whole units and payload 2 amounts as hundredths of a unit. Preserve the source ID and both source version values in the published record. For any other pair, reject without publishing a record.

**B: structured clauses**

```text
Allowed (envelope_version, payload_version):
  (1, 1)
  (2, 1)
  (2, 2)
Any other pair -> reject; publish no record.
Decode envelope using envelope_version.
Decode payload using payload_version:
  1: amount in whole units
  2: amount in hundredths of a unit
Published record retains source ID, envelope_version, payload_version.
```

**Challenge:** Do terms name original fields, not rewritten effective versions? Does a table represent exhaustive allowed combinations or examples? Does the arrow specify a consequence or temporal transformation? Test (2,1) versus (2,2) with the same numeric input and unsupported pairs. D2 must settle such symbols or avoid them.

### C07 — concurrent ownership (P1–P4)

**A: concise conventional prose**

A claim that succeeds atomically compares the current slot owner with none and assigns the requesting worker as owner. The slot never exposes more than one owner. With the slot initially free, two competing claim requests, no intervening release and both requests completed, exactly one returns WON and owns the slot. The other returns BUSY.

**B: structured clauses**

```text
Invariant: observable slot owner count <= 1.
Successful claim by worker:
  atomic compare owner = none and assign owner = worker.
Scope for result obligation:
  initially free slot
  two competing requests
  no release during both requests
  both requests complete
Results:
  exactly one worker: WON; owns slot
  other worker: BUSY
```

**Challenge:** Formatting cannot make an operation atomic. The eventual completion of the two requests is not guaranteed by this contract. Referents "one worker" and "other worker" need unambiguous binding. Evaluate a schedule with two reads before writes and distinguish final single ownership from both callers receiving success.

### C08 — durable commit and idempotency (P1–P5)

**A: concise conventional prose**

A success acknowledgment follows durable commit of the queue item and receipt. After crash/restart, an acknowledged request has exactly one item for its ID. A retry of a committed ID with the same payload returns that receipt without creating an item; a different payload returns CONFLICT without mutation. A crash before acknowledgment may leave zero or one committed item, never two. Eventual successful retry establishes exactly one. The contract excludes loss of the durable medium and queue consumption or removal during the scenario.

**B: structured clauses**

```text
Scope: request ID + immutable payload; crash/restart.
Exclude: loss of durable medium; queue consumption or removal.
Commit item and receipt as one recoverable logical effect.
Success acknowledgment: only after durable commit.
After crash/restart of acknowledged request: exactly one item for ID.
Retry committed ID:
  same payload: return stored receipt; create no additional item.
  different payload: CONFLICT; no mutation.
Crash before acknowledgment:
  committed item count for ID: 0 or 1.
  after eventual successful retry: count = 1.
```

**Challenge:** "same ID" binds the existing request, not necessarily a just-received retry of an uncommitted command. Both forms preserve the observable recovery contract as a candidate reading; neither specifies transport progress, durable mechanism or internal recovery algorithm. Test crash after commit before response; verify same receipt and no additional item. Preserve the distinction between observed acknowledgment and durable state.

### C13 — authority and version applicability (P1–P4)

**A: concise conventional prose**

New work starting after approval of revision R2 follows R2. An explicitly pinned recovery operation follows R1 instead. Generated views, explanatory notes and tests do not override the applicable approved contract. Report unresolved conflicts and stop affected work pending resolution. Newer artifact creation time cannot select authority.

**B: structured clauses**

```text
Authority: applicable approved governing contract.
Applicability:
  new work starting after R2 approval: R2.
  explicitly pinned recovery operation: R1.
Derived views, notes, tests: no override authority.
Unresolved conflict: report; stop affected work pending resolution.
Artifact creation time alone: cannot select authority.
```

**Challenge:** The second applicability rule is the explicit recovery exception. D2 must make overlapping scopes and precedence clear; a list is not automatically ordered. Compare an unapproved R2, stale quick reference, contradictory tests and a pinned recovery operation.

## 4. Shared authority model for people and agents

**Proposal, not yet a decision:** keep one approved, versioned artifact for each governing requirement, with stable IDs and effective scope. Store human-readable explanation or examples alongside the canonical rule or link to it. Agents consume that same version, normally in source Markdown. Optional derived compact or expanded views must carry source identity; they must not become independently editable competing contracts. External authority (for example a formal model) must be explicitly identified. A conflict or unsupported interpretation is a blocker for the affected work, not a license to improvise.

The D2 experiment should test whether a compact view can be reliably produced without semantic drift; CSPE does not require a separate machine authority. A reference checker should ultimately distinguish malformed, unsupported and structurally valid statements; validity alone must not attest correctness, completeness or author approval.

## 5. Recommended first D2 experiment

Design the smallest **bounded experimental kernel** around F01–F06 and F11 (identity, predicates, quantifiers, logic, modality, operation roles and comparison). Exercise C02, C03, C10, C11 and C17 first; extend to C01 and C04 where the state/effect and version concepts become necessary. The remaining families stay in the corpus as pressure tests and motivate extensions, not automatic first-version grammar.

1. Use C02, C03, C10, C11 and C17 as initial discovery/development fixtures. Specify literal semantics, binding, quantifier domains, grouping, modality and unknown handling. Include domain vocabulary definitions.
2. For each candidate form, map every applicable numbered proposition to visible clauses or explicit binding/semantics. Ask a reviewer to reconstruct the reference meaning without seeing the original form; compare to the intended propositions and negative discriminators.
3. Test omitted, misplaced or inverted conditions: necessity/sufficiency, negation scope, quantifier order, boundaries, identity versus equality, rejection versus unknown. Compare against a carefully written plain-English baseline and an explicit structured baseline, with the same information and definition context.
4. Record accepted/rejected/unsupported constructs and reasons. Use deliberate minimal pairs that change only one distinction. For the first grammar candidate, require unambiguous written interpretation for supported constructs; do not claim the grammar guarantees correct author intent.
5. Add state, transition, concurrency and external-authority constructs only where the initial kernel cannot express the corresponding corpus cases faithfully. Do not decide the lexicon count in advance.
6. Before running D4, hold out new unseen cases, include multi-rule requirements, and preregister evaluation methods. The published discovery corpus is development material, not independent held-out evidence.

**Proposed later evaluation:** randomize/counterbalance form order for human readers; record correctness and time against proposition-level rubrics. For agents use matched model/settings/context and comparable tasks, repeated runs where feasible, blinded independent scoring of actual implementation and discriminating regressions, and count meaningful review findings, rework cycles, time and all observable tokens (input, output, review and corrections). Document unobservable costs. Match source semantics and definitions before comparing tokens. Keep model and tokenizer versions, task IDs, harness settings and source revisions. Report uncertainty, failures and selection effects; do not infer gains from shorter text alone.

## 6. Gaps and limitations

- Nineteen synthetic contracts and seventeen targeted source entries are starting coverage, not a representative statistical sample or proof of minimality.
- Corpus lacks multi-system distributed partitions, clocks and causal ordering across hosts, probabilistic/numerical approximation, security threat models, accessibility/usability, localization, large architecture graphs and detailed mathematical algorithms. Add cases when these materially challenge the design.
- No systematic word-frequency analysis, reader/user test, agent run, token count, parser implementation, model check or formal semantics equivalence proof has been performed.
- No controlled assumption about articles, copulas, punctuation, naturalness, exact vocabulary count or preferred notation has been established. In particular, omitting articles may lose reference and cardinality; replacing every copula may obscure identity or state.
- Full-source research is required before borrowing formal semantics or claiming alignment with a standard. External references are informational and retain their own rights.
- Issue acceptance requests review of these artifacts; D1 is not approved or D2 started merely by writing this report.
