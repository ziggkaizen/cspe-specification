# CSPE experimental trace profile K1

**Status:** Proposed, non-normative D2.2 extension.  
**Identifier:** K1, Markdown fence `cspe-k1`. Pin the exact Git revision of this design and [K0](kernel-k0.md).  
**Basis:** [D1 reference corpus](../research/corpus/d1-reference-corpus.md) and [K0 assessment](../research/evaluations/d2-1-k0-evaluation.md).

K1 reuses K0's typed terms, predicates, formula logic, binding, rule clauses and local modalities. It adds a small model of sequential observations. K0 remains unchanged. K1 is not a language for execution, a concurrency model or a model checker.

## 1. Scope and trace model

A K1 fragment constrains each **complete finite sequential trace** in its declared contract scope, not just one recorded example. A trace consists of a finite ordered sequence of distinct event occurrences and the boundary snapshots around those occurrences:

```text
s0 -- e1 -- s1 -- e2 -- s2 ... -- en -- sn
```

For n events there are n+1 snapshot identities. Even if two snapshots have equal observed state values, they are different identities unless they are the same boundary. Repeated occurrences of the same operation have different event identities. The trace starts at its explicitly declared observation boundary and ends at its explicitly declared completion boundary. A zero-event trace has one snapshot, both initial and final. One fragment has one trace; separate traces do not share event or snapshot identities. Evaluate the rules for every trace covered by the scope, including nonconforming traces. Here complete means complete observation of the declared scope, not necessarily completion of the whole application or lifecycle. For an invariant scope, a fully observed lifecycle prefix is a complete trace of that prefix; it is not proof that the lifecycle has terminated.

An event is a domain-observable occurrence or logical step. A snapshot is the observed state at a defined boundary. A trace need not contain unrelated internal instructions, but its domain contract must define the observation granularity so that no relevant operation, store mutation, response, or state change is hidden. A relevant event and its pre/post states must be represented even if the final state ultimately returns to its initial value. A step may represent a combined domain observation; grouping multiple implementation operations into one step does **not** establish implementation atomicity.

The glossary accompanying the fragment must specify:

- Actor/entity domains and attributes as in K0; trace boundary (e.g. one completed import attempt or a ticket lifetime segment from creation); observation granularity and event classification.
- Which domain facts are immutable for the trace, which values depend on an explicit snapshot, and which predicates identify actual event occurrences. Include complete state projections for any equality claim.
- What counts as completion and whether a trace may be empty. Define actual trace scope independently of the obligations being tested. A failed implementation may not evade a rule by calling its completed response "out of scope".
- Any environment assumptions and facts/external authority required, including where observations are incomplete. No hidden assumption that unrelated work is forbidden across the application.

K1 does not require logs, an event bus, event-sourced architecture or extra runtime instrumentation by itself. A trace is a mathematical observation model. An implementation must nevertheless supply adequate evidence to justify its conformance claim.

## 2. Seven predefined names

K1 adds two built-in entity domains, two constant terms, two total snapshot functions and one Boolean predicate. No new general-purpose control flow, action, transition or temporal-logic keyword.

| Name | Type/signature | Meaning |
| --- | --- | --- |
| `Event` | entity type | All distinct event occurrences in the current trace. |
| `Snapshot` | entity type | All boundary snapshots in the current trace, including INITIAL and FINAL. |
| `INITIAL` | Snapshot term | s0, before the first event or sole boundary in an empty trace. |
| `FINAL` | Snapshot term | sn, after the last event or sole boundary in an empty trace. |
| `pre(Event): Snapshot` | value function | Snapshot directly before the given event ei, namely s(i-1). |
| `post(Event): Snapshot` | value function | Snapshot directly after ei, namely si. |
| `before(Event, Event)` | predicate | True exactly when the index of the first event is strictly less than the second. |

These names are predefined, case-sensitive, and reserved in K1 only. No redeclaration, shadowing or enum collision. The domain may declare other entity types and references, but cannot manufacture Event or Snapshot identities not in the trace. The ordering predicate before is irreflexive, asymmetric, transitive, and total on distinct events within one trace. It is not a clock, duration comparison, causal/happens-before relation across concurrent threads or a relation between snapshots. No default time unit.

For each adjacent event pair, post of the earlier event is the same snapshot identity as pre of the next event. pre and post of the same event are different snapshot identities even if their projected values match. No pre/post of a snapshot, no event outside the trace. K0 equality compares Event or Snapshot identity; it cannot compare full state unless a defined state projection is supplied. A domain function taking a Snapshot selects that explicit boundary rather than relying on unstated "current" state.

## 3. Rule interpretation

K0 declarations, rules, modalities and formula semantics apply within the trace scope. Event and Snapshot are finite domains; their members are defined by the trace, not by an implementation's selected success records. Other entity types retain K0 semantics.

- An assertion like `MUST EXISTS event IN Event (reply(event, request))` requires at least one matching occurrence in every complete scoped trace for that binding; it is not an eventuality guarantee on uncompleted traces. A forbidden occurrence uses `MUST NOT EXISTS ...`.
- `before(validation, write)` means strict order, not just coexistence or earlier line in the specification. To require an earlier validation for each write, bind each write and require existence of an appropriate validation before that write. Merely asserting that every existing validation precedes a write does not require any validation to exist.
- A state invariant uses `FOR ALL snapshot IN Snapshot:` and a defined state predicate/value at that snapshot. It covers every modeled boundary including both endpoints, not unobserved physical intermediate states.
- A transition rule uses explicit `pre(event)` and `post(event)` state predicates. The allowed changes can be stated as a disjunction over named pre/post pairs with explicit same-state alternative or guard. It constrains possible changes; it does not require any transition to occur. Event identity is not state identity.
- Initial and final state obligations compare values at INITIAL and FINAL. An empty trace can satisfy a universal event constraint vacuously; require existence where the contract needs an event. If the scope is a completed action, completion must be determined from the observed boundary, not from whether the required action occurred.

K0 action clauses remain local modality on a named actor/action/argument tuple in the stated decision scope. In K1, if an action corresponds to actual event occurrences, the glossary must explicitly identify the event predicate or projection that witnesses that occurrence. No mapping follows from matching spelling. MUST/MUST NOT require/forbid occurrence within the completed trace (if explicitly so mapped); MAY grants local authorization without requiring occurrence. Contradictions are treated as in K0. For partial lifecycle segments without a completed action scope, use event/snapshot assertions instead of importing K0 action obligation as a deadline.

### No effect vs unchanged final state

These examples use domain-defined `mutates(Event, Resource)` describing every relevant actual mutation, including mutations undone later, and `image(Resource, Snapshot): Image` containing the complete relevant state projection.

```text
MUST NOT EXISTS event IN Event (mutates(event, resource))
MUST image(resource, INITIAL) = image(resource, FINAL)
```

The first requires no mutation occurrence; the second requires only exact endpoint equality. Neither implies the other without the domain's coverage and effect definitions. A write of the same value might still be a prohibited write occurrence. To forbid even attempted writes, define and prohibit a distinct attempt predicate. A rollback can restore endpoints after a mutation and still violate a no-mutation rule. For invariants on every snapshot, quantify each snapshot; endpoint equality alone is insufficient. For failure events, name the failure/result occurrence and required effects/response separately. A restored endpoint does not imply rollback was atomic, durable, or safe during a crash.

## 4. Readable example

The domain declares one Ticket entity throughout each lifecycle prefix, a state function over snapshots and named state labels. The following only constrains two states and initial state, not delivery timing or receipt completeness.

```cspe-k1
TYPE Ticket ENTITY
TYPE Status ENUM DRAFT, READY
VALUE status(Ticket, Snapshot): Status

RULE LIFE_01:
  FOR ALL ticket IN Ticket:
    MUST status(ticket, INITIAL) = DRAFT
    FOR ALL event IN Event:
      IF status(ticket, pre(event)) = READY:
        MUST status(ticket, post(event)) = READY
```

Since the enum has just two members, Draft may remain Draft or move to Ready; Ready may not return to Draft. No event is required. The evaluation uses separate guarded rules for each pre-state in a larger lifecycle. K1 keeps the K0 single-line formula grammar; long transition conditions may be cumbersome. A transition table or explicit FROM/TO syntax is a readability alternative, not part of K1. Avoid adding cosmetic shorthand until comparative evidence favors it.

## 5. Exact grammar delta from K0

Read [K0 §4](kernel-k0.md#4-written-grammar-candidate) for the underlying grammar. K1 changes only fragment fence and predefined environment, plus permits two predefined constants as terms. The constants already fit K0's lexical name alternative; name resolution is extended rather than introducing a conflicting production.

- Fence: `cspe-k1` instead of `cspe-k0`. Same body grammar, two-space indentation, single-line clauses, declarations first, no comments. K0 lexical name, comparison typing, variable scope and formula grouping remain unchanged.
- Preload Event and Snapshot as entity types, INITIAL and FINAL as Snapshot constants, pre and post as value functions, before as predicate with the signatures in §2. These need no declarations and cannot be redeclared. Future tooling must resolve names against the selected profile; a K0 declaration using one of these names may require an explicit rename to migrate, not reinterpretation.
- Extend K0's term name resolution rule "bound variable or declared enum member" to "bound variable, declared enum member or predefined Snapshot constant". The call grammar and argument lists are unchanged. Quantification over Event or Snapshot is entity quantification under K0. Type and role validation applies to all predefined names.
- The K1 glossary must identify a trace scope. A structurally valid block without a complete and defined trace/observation model is unresolved; grammar acceptance alone cannot establish scope or conformance. Incomplete observation is not an invalid syntax error.
- Predefined function signatures are total. User-defined functions remain total on their well-typed domain as in K0. For a field present only for a particular event kind, use a typed entity domain for actual instances with that field, an explicit option value, or a relation; do not silently invent placeholder values.
- No implicit termination, event existence, snapshot equality, elapsed time, start/end scope, actor grant, total ordering across histories, mutation semantics, event-to-action conversion or atomicity.

All K0 reserved tokens remain reserved. K1 adds no new structural keyword; its seven case-sensitive predefined names are reserved from redeclaration in this profile. No claim of machine acceptance or full interoperability; deterministic implementation belongs in D3.

## 6. Complete interpretation, bounded observations and review

The requirement is over all histories in declared scope. A finite concrete trace can falsify a universal requirement if it witnesses a violation; successful finite observations alone cannot prove all possible traces conform. Before assessing a concrete trace, identify the source revision, trace scope, completeness and state projection coverage. An incomplete trace with no observed failure is **inconclusive**, not PASS. If an apparent counterexample depends on a missing event or value, report unresolved rather than infer absence; a directly established violation can still be reported even in incomplete evidence.

Do not use a partial trace ending before a response as proof that a response never occurs. Conversely, a complete response trace lacking required validation is a violation, not a vacuous true implication. K1 has no fairness, deadline, eventual progress or duration semantics; it cannot prove completion or guarantee that every attempt terminates. No concurrent interleaving, linearization, crash consistency, distributed ordering or storage durability is established by using steps.

### Structural completeness and shared authority

K0's C02 allowance issue is not solved by global closed-world semantics. A *local structural contract* may state in its scope definition exactly which choices its rules completely constrain (e.g. order line count and identifier/product reuse). Under that declared completeness, a well-typed shape satisfying every named constraint is admissible **for those choices only**; no application admission or unrelated permission follows. If completeness is missing, satisfying a subset establishes only that the subset was not violated. Explicit local MAY remains the only action grant form aside from MUST in the same scope. No new completeness keyword is justified yet; scope remains reviewed prose, not executable metadata. A later vocabulary/grammar study must assess a typed scope declaration against the C02 discriminators.

Keep one canonical contract. K0 and K1 are candidate profiles, not independently authored human and agent truths. The case exercises use prose and candidate blocks for comparison; do not maintain variants as two governing specifications. Exactly preserve domain definitions, authority and revision when deriving a view.

## 7. Deferred constructs and next decision

- C01/C04/C06 motivate strict order, boundary values and reachable-state constraints. C10 motivates decision/processing boundary and permission versus observation.
- C07 requires a concurrency observation model and a separately defined atomic/linearization boundary; C08 requires recoverable durable effect and cross-crash identity/history (not merely endpoint equality); C09 requires clocks, time/continuity and liveness. These require separate review in D2.3.
- Source authority, policy precedence, SHOULD deviations, proof/evidence status, richer containment/projection and optional value representation remain open. The name inventory is not a core English dictionary. No token, human or agent performance measurement follows.
- Review the [K1 evaluation](../research/evaluations/d2-2-k1-evaluation.md) against the corpus, including partial/conditional mappings. Do not freeze K1 or promote it to a release on the basis of these exercises.
