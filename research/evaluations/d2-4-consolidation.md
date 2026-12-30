# D2.4 — Consolidation, final pressure cases and D3 scope

**Status:** Author assessment, not independent review or release acceptance.  
**Candidate:** [D2-C1](../../design/d2-candidate-c1.md). [D1 corpus](../corpus/d1-reference-corpus.md) remains the reference. K0/K1/K2 stay unchanged, pinned in the candidate. This is not a complete translation of every case or evidence of human/agent comprehension.

## C12 — Verified identity at mutation time

**Scope/glossary:** One completed configuration write decision per Attempt, including erroneous/multiple actual writes attributable to it. Resource denotes verified stable resource identity, not display name or path; distinct identities may have the same name. checked_at is the actual original check boundary; gate_at the actual final mutation authorization/refusal decision boundary, independently of whether permission is established (for rejected attempts it is the refusal decision). verified(attempt,resource,snapshot) means the attempt's actual resolved target was successfully verified to that exact identity at that boundary. Within a complete observation this relation has zero or one verified identity; unresolved/ambiguous resolution has none. Unknown evidence about resolution is not evidence of actual unresolved resolution. granted means a current owner grant covers that same identity for this attempt. Writes identifies every actual write target, including an unintended target, independently of resolution/grant; pre(event) is its actual mutation boundary. outcome is the actual final result including erroneous SUCCESS or ERROR. No promise to write merely because the identity/owner gate is satisfied; other gates are outside scope. Changes to identity between original check and actual mutation refute the authorization; reauthorization under a different ID would require a new governing decision, not implicit transfer.

**Controlled prose:** Each actual write must target the same verified stable ID as the original check, verified at the actual mutation boundary, with a current owner grant for that ID. Reject if the final resolved identity is unknown, differs from the checked ID, or lacks a current grant; do not write. Neither a matching name nor an earlier grant alone authorizes writing.

```cspe-d2-c1
TYPE Resource ENTITY
TYPE Attempt ENTITY
TYPE Result ENUM SUCCESS, REJECTED, ERROR
VALUE checked_at(Attempt): Snapshot
VALUE gate_at(Attempt): Snapshot
VALUE outcome(Attempt): Result
PREDICATE verified(Attempt, Resource, Snapshot)
PREDICATE granted(Attempt, Resource, Snapshot)
PREDICATE writes(Event, Attempt, Resource)

RULE C12_R1:
  FOR ALL attempt IN Attempt:
    IF NOT EXISTS resource IN Resource (
      verified(attempt, resource, checked_at(attempt))
      AND verified(attempt, resource, gate_at(attempt))
      AND granted(attempt, resource, gate_at(attempt))):
      MUST outcome(attempt) = REJECTED
      MUST NOT EXISTS event IN Event (
        EXISTS target IN Resource (writes(event, attempt, target)))

RULE C12_R2:
  FOR ALL attempt IN Attempt:
    FOR ALL event IN Event:
      FOR ALL target IN Resource:
        IF writes(event, attempt, target):
          MUST verified(attempt, target, checked_at(attempt))
          MUST verified(attempt, target, pre(event))
          MUST granted(attempt, target, pre(event))
```

| Proposition | Mapping and limitations |
| --- | --- |
| P1 | R2 independently binds each actual target and requires verified stable ID at pre(event). |
| P2 | R2 current grant for exact target at same boundary; R1 gate check necessary, not sufficient. |
| P3 | R1 rejects absent, different or ungranted verified identity; R2 catches any later write mismatch, even when earlier final gate looked valid. |
| P4 | Entity identity and glossary resolution never infer equality from display name. |

Discriminators: alias resolves to same verified identity passes this gate; identical name on another ID does not; changed ID with its own grant still cannot substitute the original checked target; revoked grant, unknown identity, wrong actual target even with a separate grant, or second incorrect write after a valid one all fail. Valid gate need not result in write. No proof of atomic resolution-and-mutation or OS-level stable identity: observation at mutation boundary must be justified independently (K2 conventions); an exposed race cannot be hidden as one step. If an actual write violates R2, a later rejection cannot legalize it. A gate decision cannot be chosen retrospectively to erase the failing mutation. Source does not specify exact authorization platform, grant validity mechanism or all error handling.

## C16 — Explicit migration and backward compatibility

**Scope/glossary:** One completed healthy read or explicit migration attempt against an existing valid settings record, schema V1 or V2. Settings identifies the record/operation scope. mode is the actual requested READ/MIGRATE, outcome actual SUCCESS/FAILURE (not a planned result). All relevant actual store mutations and committed durable boundaries are recorded, including same-value writes and undo; physical uncommitted staging is not a committed schema. version, name, locale and theme_slot are actual values at each boundary; theme_slot is an exact ordered Text slot of zero/one values, absent or present, and system_theme(settings) is the singleton system value. image is the complete exact durable record image, losslessly represented as Text including stored bytes (not a checksum or selected fields); complete_record means the observed committed record independently satisfies its full declared schema, including required fields. commits(event,settings) identifies actual migration commit of the whole logical record, not a log message; mutates includes all actual settings-record mutations, including actual record-changing commits. This case assumes an otherwise healthy read environment for demonstrating support, not universal successful read on hardware failure. Read success means actual read of the supported record; the source does not specify the exact API response representation. Correctness of that representation requires the read API contract.

**Controlled prose:** Support reads of both versions without mutation. For explicit successful V1 migration, commit a complete V2 preserving name and locale and adding system theme. Failed migration leaves the original record exactly unchanged at the final boundary and exposes no durable partial version. Already-V2 repeat leaves the record unchanged, without resetting a user theme or writing the same value. Every observed committed record is complete. No automatic migration because of a read.

```cspe-d2-c1
TYPE Settings ENTITY
TYPE Mode ENUM READ, MIGRATE
TYPE Result ENUM SUCCESS, FAILURE
TYPE Version ENUM V1, V2
TYPE ThemeSlot SEQUENCE Text
VALUE mode(Settings): Mode
VALUE outcome(Settings): Result
VALUE version(Settings, Snapshot): Version
VALUE name(Settings, Snapshot): Text
VALUE locale(Settings, Snapshot): Text
VALUE theme_slot(Settings, Snapshot): ThemeSlot
VALUE system_theme(Settings): ThemeSlot
VALUE image(Settings, Snapshot): Text
PREDICATE complete_record(Settings, Snapshot)
PREDICATE mutates(Event, Settings)
PREDICATE commits(Event, Settings)

RULE C16_R1:
  FOR ALL settings IN Settings:
    FOR ALL snapshot IN Snapshot:
      MUST complete_record(settings, snapshot)
    IF mode(settings) = READ:
      MUST outcome(settings) = SUCCESS
      MUST NOT EXISTS event IN Event (mutates(event, settings))
      MUST image(settings, FINAL) = image(settings, INITIAL)

RULE C16_R2:
  FOR ALL settings IN Settings:
    IF mode(settings) = MIGRATE:
      IF version(settings, INITIAL) = V2:
        MUST NOT EXISTS event IN Event (mutates(event, settings))
        MUST image(settings, FINAL) = image(settings, INITIAL)
      ELSE:
        IF outcome(settings) = FAILURE:
          MUST image(settings, FINAL) = image(settings, INITIAL)
        ELSE:
          MUST EXISTS event IN Event (commits(event, settings))
          MUST version(settings, FINAL) = V2
          MUST name(settings, FINAL) = name(settings, INITIAL)
          MUST locale(settings, FINAL) = locale(settings, INITIAL)
          MUST theme_slot(settings, FINAL) = system_theme(settings)
        FOR ALL event IN Event:
          IF commits(event, settings):
            MUST version(settings, post(event)) = V2
            MUST name(settings, post(event)) = name(settings, INITIAL)
            MUST locale(settings, post(event)) = locale(settings, INITIAL)
            MUST theme_slot(settings, post(event)) = system_theme(settings)
```

| Proposition | Mapping and limitations |
| --- | --- |
| P1 | R1 supports healthy completed reads of both initial versions, prohibits mutation and pins exact image. Actual read API result shape remains external. |
| P2 | R2 requires actual complete V2 commit on successful explicit V1 migration and exact preserved values and default theme at commit/final; R1 checks every committed boundary. |
| P3 | R2 requires unchanged complete original image at final failure boundary, R1 forbids partial durable state at any observed boundary. This does not itself prove physical rollback/durability across crashes or unchanged state at an earlier failure response boundary. |
| P4 | R2 forbids actual mutation even if a repeated V2 write restored identical image; user-selected theme retained. No extra requirement for repeat response code beyond source. |

Discriminators: V1 reads do not upgrade, V2 reads remain supported, no same-value write; successful V1 commit preserves name/locale and default theme; a misleading success without actual commit or wrong field fails; a partial committed V2 later rolled back violates the invariant; failed V1 with changed bytes fails; repeat V2 must retain dark theme. An uncommitted staging image is not a published partial record. The candidate does not require a particular physical migration/transaction protocol, make guarantees about storage-medium loss, or settle broader crash recovery. The commit evidence must be real and match complete durable state. Neither endpoint nor successful tests imply the whole contract.

## Corpus coverage ledger

Exercised means at least one candidate block and finite hand-encoded semantic check exist for the case; it does **not** mean a complete translation, formal proof, structural parser acceptance or independent reader test. "Scoped" means all numbered propositions mapped under explicit definitions with noted limitations; "partial" means a material proposition or interpretation remains outside/conditional. Unexercised cases are not implementation commitments.

| Case | Assessment | Remaining boundary |
| --- | --- | --- |
| C01 | Exercised, scoped/partial | K1; failure response boundary, physical rollback/atomicity and nontermination not inferred. |
| C02 | Exercised, scope-dependent | K0; P3/P4 local structural completeness remains reviewed prose, not implicit grant. |
| C03 | Exercised, scoped | K0; complete local policy; no external precedence. |
| C04 | Exercised, partial | K1; numeric version gate, exact publication fields; malformed fields and broader durable retention/dispatch ordering unresolved. |
| C05 | Unexercised, partial potential | Can express necessary gate; effective approval authority and SHOULD/recommendation deviation not supported. |
| C06 | Exercised, scoped | K1; all defined boundary invariants; no timing, invisible states or liveness guarantee. |
| C07 | Exercised, evidence-dependent | K2; genuine indivisible observation and all relevant concurrent schedules require evidence/formal model. |
| C08 | Exercised, evidence-dependent | K2; committed/restored projections, sequential retries; general concurrent retry and progress out of scope. |
| C09 | Exercised, scoped | K2; exact clock/continuity and matured interval; unknown observation and outage recovery unresolved. |
| C10 | Exercised, partial | K0/K1; strict check-before-work on valid branch is proposed elaboration, not accepted corpus wording. |
| C11 | Exercised, scoped | K0; exact typed values/complete supported domain; not finite proof of universal equality. |
| C12 | Exercised, evidence-dependent | D2-C1; actual mutation boundary and stable ID verification require platform evidence. |
| C13 | Unexercised, partial potential | Approval/version/pin precedence and source conflict resolution remain human authority; no executable authority language. |
| C14 | Unexercised, partial potential | Typed exact facts and scoped quantification useful; epistemic evidence/generalization not a proved language construct. |
| C15 | Unexercised, partial potential | Directed relations/local modalities supported; direct versus transitive closure requires explicit glossary, no graph primitive. |
| C16 | Exercised, scoped/partial | D2-C1; healthy read, exact durable projection, endpoint failure and complete schema; broader response/recovery scope remains external. |
| C17 | Exercised, scoped | K0; explicit UNKNOWN; no absent-info default or overall permission from a passed gate. |
| C18 | Unexercised, partial potential | Cardinality/outcome rules promising; complete requested/observed membership, diagnostics and empty cases not yet translated. |
| C19 | Unexercised, partial potential | Exact field shape and guarded consent promising; arbitrary recursive containment/all output surfaces not covered. |

13/19 cases exercised to date; six not translated/tested. Existing experimental blocks use their versioned fences, not automatically validated D2-C1 examples. The consolidated grammar retains their constructs, but names newly reserved by later profiles and lexical/typing constraints may require migration. Preserve the exact older evidence; D3 should perform explicit conversion and reject unsupported legacy forms rather than silently reinterpret. No claim of full conformance or semantic coverage from this ledger.

## Readable formatting comparison and decision

One-line canonicalized guard in K0–K2 can be very long, particularly C08/C09. D2-C1 permits exact parenthesis-delimited continuation with a single two-space continuation level. The wrapped C12 conditions use the same nested quantifier/connector structure, with no new logical operators. Physical formatting is not inference; a folded line must still pass written grammar. A structured transition table, infix English predicate syntax, LET binders, optional types, scopes as keywords, or qualified enum names may reduce perceived verbosity but would introduce untested language rules. Defer; compare with concise controlled prose and the same glossary in D4, with blinded independent interpretation scores. Formula call notation is a reviewable decision, not an observed superiority claim. No token counts or user study.

## Finite author probes and predecessor regression

[Probe](d2-4-probe.mjs) was executed as a JavaScript function during authoring; rerun the standalone script with `node research/evaluations/d2-4-probe.mjs`. No dependencies. It checks actual hand-encoded fixture observations against separately specified expected values **within the same author assessment**; not a K0–K2 parser or a model checker.

| Probe | Expected rows matched | Wrong alternatives distinguished |
| --- | ---: | ---: |
| C12 | 14/14 | 5/5 |
| C16 | 16/16 | 7/7 |
| Layout normalization | 12/12 | 3/3 |
| **Total** | **42/42** | **15/15** |

C12 fixtures represent exact verified stable IDs, actual target, current grant, final decision; a separate-grant wrong-target fixture distinguishes the target-matching check even when another gate would reject simpler examples. C16 uses complete synthetic observed record values (including exact encoding marker), mutation and commit occurrence indices, no actual storage operations. Wrong schema/partial state, same-value write, version-specific theme or exact image mismatch are discriminated. Layout probes implement only the physical-line normalization sketch on selected valid wrap patterns and negative layout cases (including unclosed parentheses, bad indent, tab, blank continuation, declaration wrap). They do not accept/reject full grammar or validate type/role/header semantics; logical lines still require parser checks. Mutants are deliberately wrong interpretations/normalizations, distinguished by at least one row; counts are not rates of real defects. Same-author expectations and predicates can share errors.

Unchanged merged probe functions separately re-executed: K0 blob `006c06bffa990f642a0418290e85495fd78a0d63` 44/44, 17/17; K1 blob `d2f68e0cf725ab6aabecea6f347ac28f8094aead` 48/48, 19/19; K2 blob `5623bb6f0b5aa9d69555faea7233c8595e590a0a` 44/44, 28/28. Total 136 earlier finite semantic rows and 64 wrong alternatives. No grammar compatibility claim follows.

## D3 implementation boundary (proposed, subject to maintainer review)

D3 develops a **structural** validator for exactly D2-C1, not an execution engine. Prefer a small dependency-light CLI and deterministic pure parsing/validation library. Choose implementation language and packaging in D3, not here.

Input: one UTF-8 D2-C1 block body plus explicit candidate identifier (a Markdown extractor may later locate exact fenced blocks without mixing scopes). No automatic migration from K0/K1/K2 or model-generated repairs. A valid body yields deterministic typed AST (declarations, rule IDs, clauses, scoped variables, formula/value/action nodes, types, literal exact values/units), with source spans mapping original physical lines through normalization. No action execution or predicate evaluation. Lexical/syntactic/semantic-typing failure yields diagnostics with stable code, severity, source span and actionable message; fail closed, no "best guess" AST deemed valid. Exit contract proposed: 0 structurally valid; 1 invalid/unsupported body or version; 2 operational failure (IO/internal error), not a validated contract. A valid AST does not prove underlying authority, glossary correctness or behavior; report these outside scope explicitly.

First representative fixture requirements (implementation-independent expected classifications; no parser yet):

| Class | Positive/negative discriminators |
| --- | --- |
| Layout | Exact wrap/unwrapped equivalent semantic AST excluding source spans; misplaced indent, wrap without open group, blank continuation, illegal declaration wrap, unclosed/extra paren. Syntax after folding still checked. |
| Names and types | Known nominal types, built-in Event/Snapshot/Time; duplicate names, reserved binding, undefined variable, type-before-use, wrong arity and wrong role. |
| Binding and logic | Nested quantified domains, `EXACTLY 0`, grouped AND/OR; reject free variable, shadowing, ungrouped/mixed connector, comparison chain, value-domain quantification. |
| Modality | Actor/action signatures, static MUST NOT versus prohibited action; reject action predicate use, unknown action, nonentity actor, SHOULD. An actual modal conflict can be semantically unresolved, not a syntax error. |
| Equality and quantities | Valid typed integer/bytes/seconds comparisons, advance(Time,Seconds), identity/equality; reject coercion, wrong unit, malformed literal, before(snapshot,event), pre(INITIAL). |
| Source provenance | Every fixture pins candidate revision; derived AST identifies source and validation version. Do not modify original source. |
| Semantic limits | Valid but unsatisfiable requirements, incomplete observation, unknown glossary or authority must not be certified by structural validation. Report appropriate separate review status. |

D3 should first establish exact positive/negative fixtures for every supported grammar production and semantic typing boundary, including converted previous examples and new C12/C16 fragments; audit parser error behavior on malformed inputs. Use independent review of the grammar and test discriminators, not just green tests. D4 subsequently evaluates actual human and agent interpretations, implementation correctness, independent-review findings, rework and total token/time cost on held-out cases. No release or harness integration until corresponding gates are reviewed. The current candidate is a proposed bounded development target, not an approved D2 exit or released standard.
