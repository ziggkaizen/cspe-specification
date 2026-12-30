# CSPE experimental concurrency, durability and time profile K2

**Status:** Proposed, non-normative D2.3 experiment.  
**Identifier:** K2, Markdown fence `cspe-k2`; pin the exact Git revision of this document and [K0](kernel-k0.md), [K1](kernel-k1.md).  
**Basis:** [D1 corpus C07–C09](../research/corpus/d1-reference-corpus.md), [K1 case exercise](../research/evaluations/d2-2-k1-evaluation.md).

K2 retains K0/K1 semantics. It uses the existing event/snapshot mechanism for bounded observable concurrent histories and recoverable logical effects. It adds one small typed clock facility for deadlines. It is not a general concurrency calculus, storage protocol, scheduling language or model checker.

## 1. Scope and three independent questions

A K2 fragment still constrains every complete finite observation in its stated scope, including nonconforming observations. It may describe a sequential observation of overlapping concurrent operations, a history spanning a crash and recovery, or a bounded time interval. The actual scope, event granularity, identities, applicable environment assumptions and independent observation coverage must be defined as in K1. A complete observation of a prefix is not proof that a request, recovery or deadline has finished.

Separate three questions:

1. **Safety/ordering:** which events, state values, and observable order are allowed or required?
2. **Persistence:** which effects are committed and recoverable, and what must actual recovery reconstruct?
3. **Time/progress:** by when does a required result need to occur, and under which assumptions?

Neither a valid block nor a passing finite trace proves universal implementation correctness. A domain predicate's name is not evidence that it is true.

## 2. Concurrent operations without a concurrency DSL

K1 Event identifies individual observed occurrences; Snapshot identifies boundary states; before orders occurrences in one observation. Overlapping requests can be represented by distinct attempt identities and explicit invocation/response events. A complete concurrent case must state which operations overlap, what observations are visible, what order facts are established and what interleavings remain unobserved.

For an operation with invocation I and response R, a claimed successful linearization/commit point L must be within that operation's interval: before(I,L) AND before(L,R) in the discrete observation model. This strict form assumes distinct invocation, operation and response boundaries. It does not mean every implementation must expose three API calls. If boundaries cannot be distinguished, the model is insufficient without clarifying granularity. Two operations overlap if each begins before the other's response. Overlap does not imply simultaneous execution or a particular wall-clock timestamp.

For an indivisible conditional update:
- name the actual authoritative comparison and actual assignment occurrences, not merely a guessed state difference;
- identify a single legitimate observable boundary containing both the comparison and its conditional update;
- state the required current pre-state, post-state and result, and constrain every relevant observable snapshot;
- preserve all interfering operations and their visible effects. A successful earlier read alone cannot authorize a later write under a changed owner.

A combined observation is permissible only where the domain's **actual observable operation boundary** supports it (e.g. independently established exclusion or a verified linearizable operation); coalescing two exposed/racy operations or inventing a favorable ordering is not evidence. An implementation may use multiple machine instructions inside an indivisible observable operation. K2 neither demands hardware atomic instructions nor defines a primitive keyword that makes an operation atomic. A finite observed successful schedule is not a proof over all allowed schedules. If the ordering between concurrent observations is unknown, do not choose the favorable order and claim conformance. General partial-order, happens-before, race detection, fairness and scheduler semantics remain outside the profile. Use an explicitly authoritative formal model or independent implementation evidence when warranted.

## 3. Stable identity, durable effect and recovery

Keep logical identity of the command (request ID), distinct transport/processing attempt identity, actual committed record identity, queue item identity and returned receipt separate. Reusing an ID does not make a different payload equivalent. Count distinct logical item occurrences, not unique payloads, display names, physical replicas or final visible row count after deduplication.

A case spanning failure must declare:
- which logical data can survive the specified failure, with explicit failure assumptions (e.g. process crash/restart, storage-medium loss excluded);
- what actual recoverable committed record and queue item mean, separately from raw staging, volatile buffers, an intent log or an acknowledgment;
- independently established observation boundaries for commit, crash, restart completion, actual restored state, calls and responses; how command ID, payload and receipt retain exact meaning across attempts;
- what counts as actual mutation or enqueue, including an additional logical effect later undone or a same-value write when prohibited.

Use separate typed relations/projections for committed/recoverable state and actual available state after recovery. A coupled logical effect is not established by declaring a single domain variable called committed: constrain the separate projected record and queue item, and verify the correspondence and recoverability at the real boundary. Uncommitted physical staging is not itself a committed logical record; an exposed/recoverable partial effect must not be hidden by labeling it staging.

Required ack-after-commit uses an actual earlier committed effect matching the same command, payload and receipt. A crashed, unacknowledged attempt may already have committed; no acknowledgment is not proof of no commit. Preserve committed effect/receipt across modeled crashes and retries. A successful retry may return the earlier receipt without a new logical commit; preserve the exact action and result identity, not simply a count of one at the end. A conflict may require no mutation, which is stronger than final equality (K1).

For every modeled recovery completion check actual reconstructed state against the committed effects, not just a flag that says recovered. A failed or incomplete recovery does not verify a persistence requirement. A terminal failure where the governing contract requires successful recovery is a violation of that scoped obligation; a prefix with no recovery completion cannot certify recovery success or failure of a progress requirement. Actual durability depends on the stated platform/failure contract and evidence; K2 does not certify fsync, transaction commits, storage semantics, crash consistency on arbitrary media failures, or an exactly-once delivery protocol.

## 4. Typed bounded time: four additional reserved names

C09 needs an exact time coordinate and duration, not event ordering alone. Add only the following to the K1 predefined environment:

| Name | Type/signature | Meaning |
| --- | --- | --- |
| `Time` | value type | Exact rational coordinate in seconds relative to one named monotonic clock basis in the fragment. |
| `Seconds` | value type | Exact nonnegative rational duration in seconds. Not a clock coordinate. |
| `advance(Time, Seconds): Time` | total value function | Exact addition of the duration to the time coordinate in the same named basis. |
| `seconds` | unit token | Nonnegative integral Seconds literal, e.g. `30 seconds`. |

Time and Seconds are nominal, distinct types. Equality and exact numeric ordering operate only on terms of the same type, with Time values sharing the declared basis. Time coordinates may have any rational origin; Seconds values are nonnegative. No floating-point rounding, truncation, timezone, wall-clock conversion, arithmetic operator, implicit cast, cross-clock ordering, or literal Time coordinate. Values are supplied by declared domain functions with exact meaning. Seconds literals are nonnegative integers only in K2; externally supplied rational durations use typed domain functions. A K2 fragment not using Time does not need a clock basis.

In a timed fragment, name the unique trusted clock basis, unit, precision/exact observation limits and clock availability assumptions. Domain value functions such as admission_time(Admission) refer to the explicitly defined event/decision, not request arrival or finish. Total values are required by K0; an unknown timestamp cannot be assigned a fake zero or fabricated coordinate. Use an explicit alternate observation/option type or report the relevant clause unresolved. There is no universal time(Event) built-in: not all events have a trustworthy timestamp. Event order and measured time are different relations. Same-basis observations of sequential events may share a clock coordinate; an observed monotonicity violation makes the time basis unresolved/invalid, not a negative duration inferred from trace index.

### Inclusive deadline and interval assumptions

For an origin time E and inclusive limit D = advance(E, 30 seconds), a qualifying event whose actual coordinate t satisfies t >= E AND t <= D is within this interval. The syntax does not imply occurrence, clock accuracy, service availability, or termination.

Use explicit domain facts for observed horizon and continuity over the entire closed interval [E,D]. The latter means uninterrupted service and available clock for that interval, not simply true at both endpoints or the absence of a logged outage. A false premise established by a real outage means the conditional obligation does not apply; missing coverage or unknown premise is not false. Do not infer a recovery deadline after outage unless the governing source specifies one.

A rule over finite observations can require a qualifying occurrence once the deadline matures, provided the stated assumptions actually hold. Before D a missing required occurrence is not a completed deadline failure. This is a bounded timed safety test (a missed deadline can be witnessed at/after D), not an unbounded eventuality or fairness operator. It does not assert that observations will advance in time or the system will terminate. A finite prefix can witness early completion, but the full interval's assumptions may still be pending. A valid authorization to finish an admitted request is not a progress guarantee.

A horizon at D is sufficient only when the observation covers the full closed interval through D, including all relevant occurrences sharing that clock coordinate. A sample taken at D before all tied-time occurrences are observed is incomplete, not evidence of absence.

For a concrete deadline observation use the following reporting distinctions, not truth-valued reserved grammar tokens:

| Evidence condition | Deadline assessment |
| --- | --- |
| Relevant continuity premise demonstrably false | Not applicable under the scoped conditional guarantee; not a PASS or proof of recovery behavior. |
| Trustworthy horizon below D, no established disqualifying premise | Pending interval, even if an early qualifying witness is already observed. |
| Horizon or mature interval coverage, premise, or necessary occurrence/time evidence unknown | Inconclusive, unless a directly established violation is sufficient. |
| Mature interval, assumptions true and adequate coverage, qualifying occurrence established | Satisfied in this observation. |
| Mature interval, assumptions true and adequate coverage, required occurrence absent or only late | Violated. |

These statuses assess one conditional deadline; they do not grant application permission, certify all clauses, or establish universal guarantees. Where other clauses can be assessed independently (e.g. admission at E), report their actual results even while the deadline remains pending.

## 5. Exact grammar delta from K1

K2 changes the fence to `cspe-k2` and adds the signatures in §4. All other K0/K1 grammar, indentation, name resolution, binding, static and action modalities, formula grouping and types remain unchanged. No new structural keyword for concurrency, atomicity, durability or deadline.

- Preload Time and Seconds as built-in reserved value types and advance as predefined value function. They are not entity domains and cannot be quantified with FOR ALL, EXISTS or EXACTLY. No redeclaration, shadowing or collision of these names or seconds in K2.
- Extend K0 term production's typed quantity alternative `natural, "bytes"` with `natural, "seconds"`. Resolve the unit to its own type (bytes -> Bytes, seconds -> Seconds); the prior K0 unit-token rule applies type-specifically. Same lexical natural rule, exactly one ASCII space before seconds; no singular, negative, fractional or abbreviated literal syntax. Seconds does not compare to Integer, Bytes or Time; explicit exact same-type comparisons only. Time and Seconds extend the whitelist of ordered value types. No automatic addition between two Time terms or two Seconds terms. advance takes exactly (Time, Seconds) with declared single clock basis.
- A typed time value or comparison without an established named basis/evidence is unresolved, not machine conformance from grammar alone. Use the K1 complete scope semantics; not a syntax failure merely because an observation is incomplete.
- K0/K1 reserved names remain reserved in K2. A declaration in older profiles using new names may need deliberate migration; no automatic compatibility claim. No other syntax or evaluation change.

## 6. Shared glossary, authority and unresolved scope

The trace/event/state conventions for C07 and C08 are case-local applications of the existing K1 semantics, not magic reserved words. All case-specific terms and evidence duties are defined in the shared domain glossary; predicate names alone cannot stand in for proof of atomicity or durability. K2 does not introduce a separate machine truth or permit generated views to silently override one canonical approved source. Local completeness is the explicit limited scope defined in K1, not a global closed world.

Use domain-specific values only where definitions are complete enough to reconstruct their meaning. Long nested rules and repeated domain signatures impose a real reading cost. Consider a later syntax study on bounded predicate/term phrasing, multiline grouping, interval scopes and qualification of enum members. Do not adopt another syntax or mask missing semantics without proposition-level comparison.

## 7. Deferred constructs and review gate

[Case exercises](../research/evaluations/d2-3-k2-evaluation.md) assess C07–C09 under explicit assumptions and identify partial propositions. K2 does not settle arbitrary concurrency interleavings, speculative execution, weak memory, distributed or unbounded time, fairness, restart availability, disk-loss constraints, external evidence/approval authority, policy precedence, justified SHOULD deviations, arbitrary nested containment or normative status. C12/C16 still need identity-at-mutation and migration-specific pressure tests. Review exact meaning, boundary decisions and unresolved source intent before expanding. A deterministic parser/tooling or a normative release is premature; D2 must converge on a bounded candidate that can be reviewed and independently compared with the original requirements. No token, readability or agent-performance gain asserted.
