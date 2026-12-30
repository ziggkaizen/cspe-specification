# D2.1 — K0 case exercise and semantic probes

**Status:** Implementer assessment; not independent review, grammar conformance or an empirical reader/agent experiment.  
**Input:** [corpus](../corpus/d1-reference-corpus.md) merged in PR #2; [K0 proposal](../../design/kernel-k0.md).  
**Method:** For each case, preserve the corpus meaning in a concise controlled-prose baseline, then examine a K0 fragment with an explicit glossary. The proposition map identifies limitations. No change to the corpus is authorized by an experimental representation.

The domain definitions below are part of the interpretation context, not hidden assumptions supplied to just one comparison arm. No human or LLM has been asked to independently reconstruct meaning in a blinded evaluation. The finite probes at the end execute manually encoded interpretations, not K0 parsing or implementation correctness tests.

## C02 — Nested quantification and cardinality

**Scope and glossary (both forms):** One static order collection; Order, Line and Product are the corresponding entity domains, including all relevant members, not just a sample. contains(order,line) relates an order to its lines. references(line,product) relates a line to associated products. line_id(line) is the line's exact Text identifier. Distinct line entities can have equal identifier values. For this case only, the cardinality and uniqueness restrictions are the complete restrictions on the listed structural choices; no additional requirement for nonempty orders, global line IDs or product uniqueness. No application-wide permission follows.

**Controlled prose baseline:** For each order and each line in that order, the line must reference exactly one product. Two distinct lines in the same order must have different line identifiers. A product may appear on multiple lines, identifiers may repeat between orders, and an order may contain no lines under this structural policy.

```cspe-k0
TYPE Order ENTITY
TYPE Line ENTITY
TYPE Product ENTITY
PREDICATE contains(Order, Line)
PREDICATE references(Line, Product)
VALUE line_id(Line): Text

RULE C02_R1:
  FOR ALL order IN Order:
    FOR ALL line IN Line:
      IF contains(order, line):
        MUST EXACTLY 1 product IN Product (references(line, product))

RULE C02_R2:
  FOR ALL order IN Order:
    FOR ALL left IN Line:
      FOR ALL right IN Line:
        IF (contains(order, left) AND contains(order, right) AND left != right):
          MUST line_id(left) != line_id(right)
```

| Proposition | Mapping and limit |
| --- | --- |
| P1 | R1: universal bindings, scoped implication, exact count of distinct products. |
| P2 | R2: within one order, distinct line identities require different identifier values. |
| P3 | Satisfying interpretations permit reuse across lines/orders under the stated closed *structural scope*. K0 does not encode that closure or a general positive structural permission. **Scope-dependent; retain explicit glossary statement.** |
| P4 | Empty binding/false containment guards produce no obligations on lines. A zero-line order satisfies both rules; positive allowance depends on stated completeness. **Scope-dependent; retain explicit glossary statement.** |

Discriminators: empty order allowed; same product two lines allowed; same identifier across orders allowed; same identifier within order on distinct lines rejected; zero or two distinct products for a line rejected. Two repeated observations of the same product relation are not two distinct product entities. A global constraint on line IDs would wrongly reject a cross-order reuse.

**Assessment:** K0 expresses P1/P2; P3/P4 need explicit structure-policy completeness in accompanying scope. Do not replace the corpus with the block alone. This is a concrete pressure point for a later explicit scope/allowance mechanism, not a reason to assume a closed world globally.

## C03 — Local permission with prohibition

**Scope and glossary:** Complete comment-deletion policy for accounts and comments in one decision setting. Account attributes are determinate: active(account) and suspended(account) are Boolean status facts; role(account) is MODERATOR or MEMBER. delete(account,comment) is the account's deletion of the named comment within that setting. No other grant within this policy. Permission here is local; no occurrence obligation.

**Controlled prose baseline:** For every account and comment, the account may delete the comment exactly when the account is active, has role MODERATOR, and is not suspended. Otherwise the account must not delete the comment. Permission does not require deletion.

```cspe-k0
TYPE Account ENTITY
TYPE Comment ENTITY
TYPE Role ENUM MODERATOR, MEMBER
PREDICATE active(Account)
PREDICATE suspended(Account)
VALUE role(Account): Role
ACTION delete(Account, Comment)

RULE C03_R1:
  FOR ALL account IN Account:
    FOR ALL comment IN Comment:
      IF (active(account) AND role(account) = MODERATOR AND NOT suspended(account)):
        account MAY delete(comment)
      ELSE:
        account MUST NOT delete(comment)
```

| Proposition | Mapping and limit |
| --- | --- |
| P1 | R1 positive and negative branches cover all eight account status combinations in the stated policy. |
| P2 | NOT suspended is necessary for the positive branch; otherwise prohibition. |
| P3 | MAY does not require occurrence. ELSE prohibits, not merely withholds a grant. |

**Assessment:** Within the exact glossary scope, all propositions expressed. K0 cannot encode precedence against other policy scopes or prove the account facts; no such claim is made. Discriminators: active moderator not suspended may act or not; suspension, inactive account and member each trigger prohibition.

## C10 — Numerical resource gates

**Scope and glossary:** Each Request is one complete batch-import request and Importer is its responsible import actor. handler(request) maps each request to that actor. record_count(request) is the actual nonnegative number of records; encoded_size(request) is the exact Bytes count of the entire encoded request including its header. process(importer,request) means proceeding into any per-record processing within this request decision; reject(importer,request) is its refusal. No implied permission from other gates. This scope says nothing about permitted execution order on a successful import.

**Controlled prose baseline:** For each request, the responsible importer may proceed under this policy exactly when the record count is at least one and at most 100 and the entire encoded request size, including header, is at most 1,048,576 bytes. Otherwise the importer must reject the request before processing any record and must not process its records under this policy.

```cspe-k0
TYPE Request ENTITY
TYPE Importer ENTITY
VALUE handler(Request): Importer
VALUE record_count(Request): Integer
VALUE encoded_size(Request): Bytes
ACTION process(Importer, Request)
ACTION reject(Importer, Request)

RULE C10_R1:
  FOR ALL request IN Request:
    IF (record_count(request) >= 1 AND record_count(request) <= 100 AND encoded_size(request) <= 1048576 bytes):
      handler(request) MAY process(request)
    ELSE:
      handler(request) MUST reject(request)
      handler(request) MUST NOT process(request)
```

| Proposition | Mapping and limit |
| --- | --- |
| P1 | R1 uses inclusive lower/upper count bounds; zero excluded. |
| P2 | Typed Bytes bound plus glossary includes header; no decimal-MB substitution. |
| P3 | AND with explicit both branches, not OR or a compensating admission score. |
| P4 | ELSE requires rejection and prohibits all per-record processing in the stated decision. The "before" ordering/evaluation boundary is **not represented as temporal semantics**. A complete runtime contract must retain the original P4. |

**Assessment:** P1–P3 and the rejection/no-processing aspect of P4 are expressed for the completed decision. No time model exists to establish when the check took place or rejection was emitted. This is a partial translation, not a substitute for the original temporal requirement. Discriminators: 100 and 1,048,576 bytes included; one higher count or byte excluded; 1,010,000 bytes allowed for a one-record request; zero records rejected.

## C11 — Ordered output equivalence

**Scope and glossary:** Input includes every supported complete input to the candidate transform and the named reference transform, not merely the fixtures. reference_output(input) and candidate_output(input) are complete observed logical output sequences for that input under their respective pinned behaviors. For this synthetic case, message IDs and outcome labels are exact Text values, not lossy renderings of larger objects. Pair fields cover the complete values. If a real domain has richer outputs, change the type definitions without dropping any fields or multiplicities. Both functions must be defined for every supported input to use this fragment; incomplete results cannot be considered equal merely by missing data.

**Controlled prose baseline:** For every supported input, the candidate must produce exactly the same ordered sequence of complete message ID/outcome pairs as the named reference. The comparison preserves every field, position and repetition. Lower memory use does not excuse an output difference.

```cspe-k0
TYPE Input ENTITY
TYPE Pair RECORD message_id: Text, outcome: Text
TYPE Output SEQUENCE Pair
VALUE reference_output(Input): Output
VALUE candidate_output(Input): Output

RULE C11_R1:
  FOR ALL input IN Input:
    MUST candidate_output(input) = reference_output(input)
```

| Proposition | Mapping and limit |
| --- | --- |
| P1 | R1 applies universally over the complete supported Input domain; glossary identifies reference. |
| P2 | Output equality is same-type ordered sequence equality, recursively comparing both declared fields. |
| P3 | Sequence length and positional equality retain repetitions; no set normalization. |
| P4 | No guard or exception for resource improvement; obligation remains universal. |

**Assessment:** All propositions expressed given the explicit exact-value type mapping and reference scope. K0 cannot itself ensure the reference pin is approved, prove that candidate and reference functions are total, or establish universal equivalence from finite observations. Discriminators: reordering, removing a duplicate, changing a result or replacing IDs fail even when selected headline counts match.

## C17 — Explicit unknown and necessary gate

**Scope and glossary:** One complete admission decision for each ExportRequest. exporter(request) is the responsible Exporter. check_result(request) returns exactly ALLOWED, DENIED or UNKNOWN from the policy checker; UNKNOWN indicates the result could not be established (e.g. service unavailable), not a finding of denial. start_export(exporter,request) is starting export at this gate. return_diagnostic(exporter,request,code) means the named exporter returns that code as the request's single final policy-refusal diagnostic for this decision. The Diagnostic type here covers these two policy-refusal codes, not every possible export response. Other export gates and progress are outside scope.

**Controlled prose baseline:** The exporter must not start a request when the checker returns DENIED or UNKNOWN. For DENIED the exporter must return POLICY_DENIED; for UNKNOWN the exporter must return POLICY_UNAVAILABLE, not a finding of denial. ALLOWED satisfies this necessary policy gate but does not itself require or authorize starting under the complete application policy.

```cspe-k0
TYPE ExportRequest ENTITY
TYPE Exporter ENTITY
TYPE Decision ENUM ALLOWED, DENIED, UNKNOWN
TYPE Diagnostic ENUM POLICY_DENIED, POLICY_UNAVAILABLE
VALUE exporter(ExportRequest): Exporter
VALUE check_result(ExportRequest): Decision
ACTION start_export(Exporter, ExportRequest)
ACTION return_diagnostic(Exporter, ExportRequest, Diagnostic)

RULE C17_R1:
  FOR ALL request IN ExportRequest:
    IF check_result(request) = DENIED:
      exporter(request) MUST NOT start_export(request)
      exporter(request) MUST return_diagnostic(request, POLICY_DENIED)
    IF check_result(request) = UNKNOWN:
      exporter(request) MUST NOT start_export(request)
      exporter(request) MUST return_diagnostic(request, POLICY_UNAVAILABLE)
```

| Proposition | Mapping and limit |
| --- | --- |
| P1 | Enum exhaustive, both non-ALLOWED values prohibit starting. ALLOWED triggers neither branch: no action requirement or explicit grant. |
| P2 | DENIED branch forbids start and requires final POLICY_DENIED diagnostic. |
| P3 | UNKNOWN branch forbids start and requires final POLICY_UNAVAILABLE diagnostic. |
| P4 | UNKNOWN is a distinct enum member with a defined unavailable-result meaning; no negative finding or Boolean conversion. |

**Assessment:** All propositions expressed for the stated completed decision and single final diagnostic domain meaning. K0 cannot model multiple transport results or deadline/availability behavior. Discriminators: unknown versus denied yield distinct codes with same block on start; ALLOWED does not automatically imply a start or grant.

## Comparison notes

The prose baselines and K0 examples use the same domain context; omissions identified above are not erased from the prose to make the K0 comparison look better. No token or time measurement has been performed. The practical candidate difference is explicit binding and typed terms versus conventional sentences. K0 currently costs more notation for simple policy rules; it may reduce interpretation errors on nested quantifiers and exact comparisons. That is a hypothesis, not an observed human/agent outcome.

The case exercises intentionally use one representation of domain value functions/predicates (call notation), and active actor/modality/action order. Compare a controlled infix-English alternative before settling the style; do not adopt both alternatives simultaneously without a canonical interpretation and evidence. For a human, glossary overhead and the costs of nested indentation are real; domain semantics must not be hidden in an implementation or duplicated in a separate human contract.

## Minimal meaning-changing pairs (author interpretation)

Examples use the case declarations and bindings above unless noted.

| Case | Candidate change | Wrong consequence / discriminating observation |
| --- | --- | --- |
| C02 | EXACTLY 1 -> EXISTS (drop count literal) | Two distinct products on one line pass; original fails. |
| C02 | Move uniqueness quantifier outside one-order containment condition | Cross-order identifier reuse can become forbidden; original permits the shape. |
| C03 | Replace the active/role conjunction with an OR subgroup, leaving suspension as a separate AND condition | Active member or inactive moderator can receive permission; original forbids. |
| C03 | MAY -> MUST in positive branch | Eligible explicit no-action outcome changes from allowed to invalid. |
| C03 | Omit ELSE | Ineligible tuples become unspecified, not forbidden. |
| C10 | 1048576 bytes -> 1000000 bytes | One record of 1,010,000 bytes wrongly fails. |
| C10 | <= 100 -> < 100 | Count 100 wrongly fails. |
| C11 | Replace exact Output equality with equality of a count or set of pairs | Changed ordering/multiplicity/outcome can pass (not all mutations distinguish each weaker comparator). |
| C17 | Replace UNKNOWN guard with DENIED (or map UNKNOWN to DENIED upstream) | UNKNOWN loses required distinct diagnostic; upstream coercion also loses epistemic distinction. |
| C17 | Add ELSE to DENIED branch with MAY start_export | UNKNOWN is granted start by that branch while still prohibited by second branch; conflict, not precedence. |

The following negative fragments are designed as future grammar/semantic fixtures, not executed parser tests. Read in the relevant case scope. Reject syntactically invalid/ill-typed constructs; flag incompatible or unresolved meanings separately.

| Fragment | Expected classification |
| --- | --- |
| `MUST active(account) AND NOT suspended(account)` | Invalid syntax: ungrouped logical connector. |
| `MUST (active(account) AND suspended(account) OR owns(account, resource))` | Invalid syntax: mixed group without nesting (assume symbols declared). |
| `MUST EXACTLY 1 product (references(line, product))` | Invalid syntax: missing quantifier domain. |
| `MUST line_id(left) = line_id(right)` outside right binding | Invalid binding: free variable, no guessing. |
| `FOR ALL account IN Account:` inside an existing account binding | Invalid shadowing. |
| `MUST encoded_size(request) <= 1048576` | Invalid type comparison: Bytes versus Integer. |
| `MUST role(account) = UNKNOWN` in C03 | Invalid undeclared enum member; UNKNOWN in C17 does not leak into C03. |
| `MUST delete(account, comment)` | Invalid role: action cannot substitute for predicate. |
| `account MAY delete(comment)` plus `account MUST NOT delete(comment)` with same applicable binding | Well-formed individually; conflicting local authorization, no silent winner. |
| `WHEN export completes:` or `account SHOULD delete(comment)` | Unsupported K0 construct; do not interpret as IF or MAY. |
| `IF service unavailable:` | Invalid free-text predicate in K0; define a typed explicit result or predicate. |
| `MUST reference_output(input) = candidate_output(input)` without a specified reference/domain meaning | Structurally possible; unresolved contract definition, not valid evidence. |

## Executed finite semantic probes

[The companion JavaScript probe](k0-probe.mjs) manually encodes selected interpretations and explicit expected outcomes from the five cases. It runs with Node.js and has no dependencies; it is not a parser, linter or production tool. The probe function was executed in a JavaScript runtime during authoring. Results below record that execution. Re-run the exact script via `node research/evaluations/k0-probe.mjs`. It exits nonzero if any expected row mismatches or a listed mutant is not distinguished.

| Case | Expected rows matched | Deliberately incorrect interpretations distinguished |
| --- | ---: | ---: |
| C02 | 7/7 | 4/4 |
| C03 | 8/8 | 3/3 |
| C10 | 20/20 | 4/4 |
| C11 | 6/6 | 3/3 |
| C17 | 3/3 | 3/3 |
| **Total** | **44/44** | **17/17** |

"Distinguished" means at least one selected row has a different outcome for that incorrect interpretation. The script prints counts by mutant; those are not rates of real defects. C02 tests finite example shapes and their admissibility under explicit structural scope. C03 enumerates eight combinations. C10 compares a synthetic boundary grid (not physical encoded requests), with local process permission and reject obligation. C11 compares six example sequences, not every possible input. C17 explicitly tests the three checker results and their local start/diagnostic outcomes. The test expectations and candidate interpretation were authored by the same author, so agreement may share mistakes. The script does not establish syntax acceptance, actor occurrence counts, temporal effects, full proposal consistency, actual implementation correctness, human comprehension or agent reliability. No independently scored run has occurred.

## Remaining corpus pressure

| Case | K0 supports in principle | Unsupported or unresolved |
| --- | --- | --- |
| C01 | Guarded rejection/result and scoped static/action constraints | Validate-before-write ordering, mutation history and atomic failure effect. |
| C04 | Version pair predicates, typed equality, guards, source-ID comparisons | Decoding dispatch semantics, effective version, publication sequence and identity/preservation across change. |
| C05 | Conditional gate, static dependency relation | Recommendation/justified deviation, actual approval and precedence over time. |
| C06 | Static state predicates and bounds | Initial/reachable-state semantics, legal transition graph, terminal behavior. |
| C07 | Snapshot ownership count, scoped decision result | Concurrent interleavings, atomic compare/update, completion scope. |
| C08 | Request identity, exact equality, local failure/retry facts | Durable commit boundary, crash/restart, multiplicity of effects over history, idempotency. |
| C09 | Comparisons if typed time domain is supplied later | Temporal triggering, elapsed time/clock assumptions, liveness, interval and deadline semantics. |
| C12 | Entity identity, scoped authorization, explicit unavailable status | Target identity pinning across check/mutation boundary and race semantics. |
| C13 | Version labels and static relations | Governing revision selection, approval authority, conflict resolution and exceptions. |
| C14 | Exact result equality in a stated scope | Provenance identity, bounded versus universal claim and evidence semantics; must not infer universal result. |
| C15 | Directed predicates and action prohibition | Native architecture hierarchy, direct/transitive graph semantics unless explicitly domain-defined. |
| C16 | Version predicates and equal-value relation | Explicit migration, durability, rollback and preservation between states. |
| C18 | Static cardinality, exact completeness, outcome predicates | Distinction between requested/observed result over request execution and complete failure behavior needs additional domain/decision definitions. |
| C19 | Scoped consent guard, static allowed projection through typed record, negative obligations | Recursive containment/projection beyond declared record, publication boundary, evolving consent and actual privacy enforcement. |

These are coverage assessments, not translations. No claim that all remaining requirements can be expressed with case-local predicates hiding their meaning.

## D2.2 handoff and limitations

1. Independently review K0 written grammar, glossary roles, proposition mapping and negative examples. Ask reviewers to reconstruct meaning without viewing the corpus, then compare with the source propositions; record differences. Do not treat the script result as that review.
2. Resolve explicit scope/completeness and local structural allowance (C02). Refine readable operand/predicate notation against the same cases; compare with controlled prose. Keep one canonical syntax per candidate version.
3. Introduce minimal temporal/transition/effect semantics driven by C01/C04/C06, preserving distinction between before/after, successful response, no mutation and unchanged final state; evaluate overlap with static K0. No generic timeline algebra, concurrent language or schema framework unless corpus demands it.
4. Extend to C07/C08/C09 and higher-risk cases incrementally after the transition semantics are clear; preserve unsupported boundaries rather than silently treating actions as booleans across all time.
5. Define D3 grammar/typing conformance fixtures after the candidate is stable. Human/agent and token performance remain D4 experiments on fresh held-out cases with defined baselines and matched meaning.

This is a bounded first candidate and a preliminary hand-authored assessment. Grammar, vocabulary, modality and domain scope are all reviewable design choices. No normative v0.1, parser, tool distribution, plugin integration or verified language-performance claim follows.
