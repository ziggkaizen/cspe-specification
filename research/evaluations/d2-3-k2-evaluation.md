# D2.3 — K2 concurrent claim, durable effect and deadline exercise

**Status:** Implementer assessment; not independent review, parser conformance or formal verification.  
**Authority:** [D1 corpus](../corpus/d1-reference-corpus.md); [K2 profile](../../design/kernel-k2.md), [K1](../../design/kernel-k1.md), [K0](../../design/kernel-k0.md). The corpus remains authoritative; baselines and experimental fragments share the same domain context. Interpret all three cases under their explicit observation scopes.

## C07 — Concurrent claim and atomicity

**Scope/glossary:** One initially free slot, exactly two completed overlapping claims by distinct workers, with no release or unrelated owner-changing operation during the interval. Claim entities identify actual attempts, not the worker alone. Worker includes all possible owners relevant to the slot. requester(claim), invocation(claim), response(claim), and outcome(claim) are the actual corresponding identities, boundaries and final WON/BUSY result. The complete observation includes both invocations and replies, all authoritative comparisons/assignments and every relevant owner state, including erroneous visible ownership. The two attempts overlap as defined in K2 §2. owns(worker,snapshot) identifies each actual logical owner in that state. compares(event,claim) is the actual free-slot comparison used to authorize that claim's update, not a speculative/preliminary check; assigns(event,claim) is the actual owner assignment for that claim, not merely a declared intent. All changes to slot owner must be attributable to an observed assignment (the scope excludes release). A shared comparison/assignment event requires an independently justified indivisible observable boundary; separate exposed operations must not be coalesced.

**Controlled prose baseline:** With the slot initially free, the two overlapping claims complete without release. Exactly one returns WON and owns the slot at the end; the other returns BUSY and cannot perform a successful ownership assignment. Every successful assignment must compare the current free owner state and assign the requester in one indivisible observable operation between its invocation and response. At every observable state no more than one owner exists. Preliminary reads do not replace that authoritative comparison.

```cspe-k2
TYPE Worker ENTITY
TYPE Claim ENTITY
TYPE Result ENUM WON, BUSY
VALUE requester(Claim): Worker
VALUE invocation(Claim): Event
VALUE response(Claim): Event
VALUE outcome(Claim): Result
PREDICATE owns(Worker, Snapshot)
PREDICATE compares(Event, Claim)
PREDICATE assigns(Event, Claim)

RULE C07_R1:
  MUST EXACTLY 1 claim IN Claim (outcome(claim) = WON)
  FOR ALL claim IN Claim:
    IF outcome(claim) = WON:
      MUST owns(requester(claim), FINAL)
      MUST EXACTLY 1 event IN Event (compares(event, claim) AND assigns(event, claim))
      FOR ALL event IN Event:
        IF assigns(event, claim):
          MUST compares(event, claim)
          MUST before(invocation(claim), event)
          MUST before(event, response(claim))
          MUST NOT EXISTS worker IN Worker (owns(worker, pre(event)))
          MUST owns(requester(claim), post(event))
    ELSE:
      MUST NOT EXISTS event IN Event (assigns(event, claim))

RULE C07_R2:
  FOR ALL snapshot IN Snapshot:
    MUST (EXACTLY 0 worker IN Worker (owns(worker, snapshot)) OR EXACTLY 1 worker IN Worker (owns(worker, snapshot)))

RULE C07_R3:
  FOR ALL event IN Event:
    FOR ALL worker IN Worker:
      IF owns(worker, pre(event)):
        IF NOT owns(worker, post(event)):
          MUST EXISTS claim IN Claim (assigns(event, claim))
      ELSE:
        IF owns(worker, post(event)):
          MUST EXISTS claim IN Claim (assigns(event, claim))
```

| Proposition | Mapping and limit |
| --- | --- |
| P1 | R1 requires exactly one successful assignment with the authoritative comparison in the same observable event, free pre-state and requesting post-owner; strictly inside invocation/response. **Indivisibility is conditional on actual adequate boundary evidence**, not deduced from the syntax or correct endpoint. R3 prevents an unclassified change from being discarded. |
| P2 | R1 exact one WON in the two-claim completed scope; final owner must be requester. The final owner count and exact one WON do not alone establish atomicity. |
| P3 | The exhaustive Result enum makes the other BUSY; R1 forbids its assignment. R2 ensures final owner uniqueness. |
| P4 | R2 quantifies all actual observation boundaries, not just final state; unobserved physical intermediate states require separate evidence. |

Discriminators: either claimant can win. Preliminary reads by both followed by a valid indivisible claim are allowed. Both winning after stale reads, successful separate comparison and exposed assignment, missing assignment, assignment after response, wrong owner and transient two-owner state fail. No event-order assertion proves every possible scheduler interleaving. Completed-claims scope must not be used as a general progress guarantee. The model cannot by itself establish that all relevant concurrent observations have been included or prove implementation linearizability.

## C08 — Durable effect, crash, retry and exact identity

**Scope and glossary:** Finite complete observations of sequential command attempts, including actual crashes, completed recoveries and retries; no queue consumption/removal within the scope and no loss of the durable storage medium. Begin before the first commit of the command IDs in scope, not after an unexplained initial durable effect. Command denotes stable logical request ID; Attempt is a distinct processing/transport attempt with request_id(attempt), exact supplied payload and actual invocation boundary. Payload/receipt values are complete exact Text representations for the synthetic case (not a lossy rendering or hash). DurableRecord and QueueItem are distinct logical identities. Each record contains immutable complete stored request identity, payload and receipt; each queue item contains its exact stored request identity and payload. record_id(record) and item_id(item) identify these stored IDs independently of membership projections, allowing detection of misbound data. A changed logical record value is a different record state/identity in this observation model; physical relocation/replication is not a new logical item. Actual duplicate logical occurrences retain separate identities, even if values match.

record_at(id,snapshot,record) and item_at(id,snapshot,item) independently identify the actual committed recoverable record and logical queue item for the stable ID at a boundary, including erroneous partial effects. Uncommitted physical staging is excluded, but exposed/recoverable partial state or effects must not be hidden. A commit(event,attempt) is an actual established durable logical commit boundary of that attempt in the stated failure model; its predicate is not a success label from the implementation. enqueues(event,attempt) identifies a new logical queue item append (not physical rematerialization of an existing committed item); mutates_effect(event,attempt) identifies every actual mutation to the scoped record/queue effect, even if undone or same-value; it includes commits/enqueues when those mutate the effect. Independently observe all such effects, not just final counts. An attempt may crash without completing: completed(attempt) means terminal logical processing decision observed, including an erroneous outcome. Ack entities are actual successful final acknowledgments; ack_attempt, ack_at and ack_receipt identify their attempt, event and exact receipt. conflict(event,attempt) is the actual terminal CONFLICT response. No positive result can be fabricated from an ACK intent/log or an absent error. A complete attempt has one logical terminal outcome (transport retransmission is not another decision); contradictory terminal outcomes are evidence of nonconformance, not hidden by this definition.

recovery_finished(event) means recovery actually reached a terminal result, successful or failed; recovery_succeeded is the actual result, not the proof of reconstructed data. available_record and available_item independently observe actual recovered logical records/items after recovery, with the same stable IDs and complete values as the committed projections. These functions describe what the evidence must establish, not a particular storage layout. This case does not claim a guarantee for incomplete recovery or unavailable storage outside the declared failure model.

**Controlled prose baseline:** Commit a record with exact command ID, payload and receipt together with exactly one logical queue item as one recoverable effect. Only acknowledge after an actual durable commit of that ID and payload, returning its exact stored receipt. No committed record/item can disappear, be replaced or duplicate across this scope. Completed same-ID same-payload retries after commit return the earlier receipt and enqueue no additional item. A completed retry with same ID and different payload returns CONFLICT, with no mutation of the effect. Crash/restart may expose zero or one committed effect before acknowledgment; completed successful recovery must reconstruct exactly the committed data, including a prior unacknowledged commit. A successful retry yields exactly one committed effect; no unconditional retry/completion guarantee. A terminal recovery failure with an already committed effect cannot qualify as successful recovery of that effect in this scope.

```cspe-k2
TYPE Command ENTITY
TYPE Attempt ENTITY
TYPE DurableRecord ENTITY
TYPE QueueItem ENTITY
TYPE Ack ENTITY
VALUE request_id(Attempt): Command
VALUE payload(Attempt): Text
VALUE invocation(Attempt): Event
VALUE record_id(DurableRecord): Command
VALUE record_payload(DurableRecord): Text
VALUE record_receipt(DurableRecord): Text
VALUE item_id(QueueItem): Command
VALUE item_payload(QueueItem): Text
VALUE ack_attempt(Ack): Attempt
VALUE ack_at(Ack): Event
VALUE ack_receipt(Ack): Text
PREDICATE record_at(Command, Snapshot, DurableRecord)
PREDICATE item_at(Command, Snapshot, QueueItem)
PREDICATE commit(Event, Attempt)
PREDICATE enqueues(Event, Attempt)
PREDICATE mutates_effect(Event, Attempt)
PREDICATE completed(Attempt)
PREDICATE conflict(Event, Attempt)
PREDICATE recovery_finished(Event)
PREDICATE recovery_succeeded(Event)
PREDICATE available_record(Command, Snapshot, DurableRecord)
PREDICATE available_item(Command, Snapshot, QueueItem)

RULE C08_R1:
  FOR ALL id IN Command:
    FOR ALL snapshot IN Snapshot:
      MUST ((EXACTLY 0 record IN DurableRecord (record_at(id, snapshot, record)) AND EXACTLY 0 item IN QueueItem (item_at(id, snapshot, item))) OR (EXACTLY 1 record IN DurableRecord (record_at(id, snapshot, record)) AND EXACTLY 1 item IN QueueItem (item_at(id, snapshot, item))))
      FOR ALL record IN DurableRecord:
        IF record_at(id, snapshot, record):
          MUST record_id(record) = id
          FOR ALL item IN QueueItem:
            IF item_at(id, snapshot, item):
              MUST record_payload(record) = item_payload(item)
      FOR ALL item IN QueueItem:
        IF item_at(id, snapshot, item):
          MUST item_id(item) = id

RULE C08_R2:
  FOR ALL id IN Command:
    FOR ALL event IN Event:
      FOR ALL record IN DurableRecord:
        IF record_at(id, pre(event), record):
          MUST record_at(id, post(event), record)
        ELSE:
          IF record_at(id, post(event), record):
            MUST EXISTS attempt IN Attempt (request_id(attempt) = id AND commit(event, attempt))
      FOR ALL item IN QueueItem:
        IF item_at(id, pre(event), item):
          MUST item_at(id, post(event), item)
        ELSE:
          IF item_at(id, post(event), item):
            MUST EXISTS attempt IN Attempt (request_id(attempt) = id AND commit(event, attempt))

RULE C08_R3:
  FOR ALL attempt IN Attempt:
    FOR ALL event IN Event:
      IF enqueues(event, attempt):
        MUST commit(event, attempt)
      IF commit(event, attempt):
        MUST enqueues(event, attempt)
        MUST before(invocation(attempt), event)
        MUST NOT EXISTS record IN DurableRecord (record_at(request_id(attempt), pre(event), record))
        MUST EXISTS record IN DurableRecord (record_at(request_id(attempt), post(event), record) AND record_payload(record) = payload(attempt))
        MUST EXISTS item IN QueueItem (item_at(request_id(attempt), post(event), item) AND item_payload(item) = payload(attempt))

RULE C08_R4:
  FOR ALL ack IN Ack:
    MUST before(invocation(ack_attempt(ack)), ack_at(ack))
    MUST NOT EXISTS refusal IN Event (conflict(refusal, ack_attempt(ack)))
    MUST EXISTS record IN DurableRecord (record_at(request_id(ack_attempt(ack)), pre(ack_at(ack)), record) AND record_payload(record) = payload(ack_attempt(ack)) AND record_receipt(record) = ack_receipt(ack))
    MUST EXISTS original IN Attempt (request_id(original) = request_id(ack_attempt(ack)) AND EXISTS event IN Event (commit(event, original) AND before(event, ack_at(ack))))

RULE C08_R5:
  FOR ALL attempt IN Attempt:
    FOR ALL record IN DurableRecord:
      IF record_at(request_id(attempt), pre(invocation(attempt)), record):
        IF record_payload(record) = payload(attempt):
          MUST NOT EXISTS event IN Event (enqueues(event, attempt))
          IF completed(attempt):
            MUST EXISTS ack IN Ack (ack_attempt(ack) = attempt)
        ELSE:
          MUST NOT EXISTS event IN Event (mutates_effect(event, attempt) OR enqueues(event, attempt) OR commit(event, attempt))
          IF completed(attempt):
            MUST EXISTS refusal IN Event (conflict(refusal, attempt) AND before(invocation(attempt), refusal))
            MUST NOT EXISTS ack IN Ack (ack_attempt(ack) = attempt)

RULE C08_R6:
  FOR ALL event IN Event:
    IF recovery_finished(event):
      FOR ALL id IN Command:
        IF EXISTS record IN DurableRecord (record_at(id, post(event), record)):
          MUST recovery_succeeded(event)
        FOR ALL record IN DurableRecord:
          IF record_at(id, post(event), record):
            MUST available_record(id, post(event), record)
          ELSE:
            MUST NOT available_record(id, post(event), record)
        FOR ALL item IN QueueItem:
          IF item_at(id, post(event), item):
            MUST available_item(id, post(event), item)
          ELSE:
            MUST NOT available_item(id, post(event), item)
```

| Proposition | Mapping and limit |
| --- | --- |
| P1 | R1–R4: coupled record/item cardinality and stored ID binding, actual commit with payload, earlier matching commit and exact stored receipt before ACK. A success response alone never creates a durable effect. Actual commit predicate/recoverability needs independent evidence. |
| P2 | R2 preserves every committed logical record/item (including values) across all modeled events; R6 checks exact membership in actual recovered state at terminal recovery, with success required where a committed record exists. **No claim about missing recovery completion or failures outside the stated model.** |
| P3 | R5 requires completed same-payload committed-ID retry to acknowledge, forbids additional logical enqueue; R4 pins the exact earlier stored receipt and prohibits a conflicting terminal outcome. R1–R3 prevent second committed effect or removal/replacement. No new commit required on a retry. |
| P4 | R5 rejects completed conflicting retry and prohibits mutation/enqueue/commit even if values would be restored; R2 preserves original effect. |
| P5 | R1–R3 allow zero or one coupled committed effect, without requiring an ACK; R6 reconstructs actual committed state, R4 makes every successful ACK/retry depend on exactly one effect. No unconditional progress or eventual success assertion. |

**Boundaries and review questions:** A single recoverable logical commit does not mandate an implementation's two physical writes occur in the same instruction. It does require both independently observed projections to be coupled at every *committed logical* boundary; physical staging and recovery mechanisms must be evaluated against that definition. R2's persistent logical identity does not forbid physical storage relocation or duplicate physical replicas representing one logical effect. R6 interprets a terminal recovery failure after commit as failure of the original recovery obligation under the stated model; broader availability/recovery scenarios remain underspecified. The corpus does not specify every outcome of a fresh request with other processing errors; this fragment constrains actual success/commit and committed-ID retries rather than invent a universal response policy. The scenario assumes nonoverlapping retry attempts (a commit already exists at retry invocation), not a concurrent duplicate-ID protocol. Whether source intent requires no transient mutation for successful retries beyond forbidding duplicate enqueue/preserving committed state is not inferred. No proof of physical crash durability, general exactly-once delivery, or eventual successful retry from finite history. A literal domain claim that an effect is durable cannot replace actual evidence.

## C09 — Expiry boundary, exact time and conditional deadline

**Scope/glossary:** One named trusted monotonic clock with exact seconds coordinates. The observation includes a session's actual expiration at E (session in scope at expiry), no reactivation or earlier removal eliminating that expiration. Broader lifecycle/early deletion is not specified. Session is stable identity. Admission is an actual completed new-request expiry-gate decision, including rejected requests; admission_time is the actual decision timestamp, not arrival or finish, and outcome its actual ADMITTED/REJECTED result. session_of maps to the session. handler maps to the responsible service. finish(service,admission) is the completion of that already admitted work, witnessed by actual finishes(event,admission); its MAY is the local expiry-policy permission for that finished decision, not a requirement to finish within the observation.

expiry(session) is E. horizon(session) is the independently established time through which this scope is observed; do not manufacture a time for unavailable observations. runs_throughout and clock_available_throughout say whether the service, respectively trusted clock, remained continuously available throughout the closed interval from first to second Time argument; not just endpoint status. Removal entities identify actual removal occurrences, removes ties each to its session, removal_time is the actual evidenced timestamp. For a fully assessable deadline the entire matured interval (including all relevant occurrences sharing its endpoint timestamp) and removal observations are complete; unknown facts follow K2 §4's pending/inconclusive evidence semantics, not Boolean false. Service outage discharges this conditional deadline only, not a new recovery-time promise.

**Controlled prose baseline:** Use the actual admission time. At or after expiry, reject new requests under this policy. Before expiry this rule does not itself require rejection or grant application-wide admission. Already admitted work may finish after expiry without an obligation to do so. If the service and clock remain continuously available throughout [E,E+30 seconds], the actual session removal must occur no later than E+30 seconds. Evaluate a missed deadline when the interval matures; incomplete observations are not success.

```cspe-k2
TYPE Session ENTITY
TYPE Admission ENTITY
TYPE Service ENTITY
TYPE Removal ENTITY
TYPE Decision ENUM ADMITTED, REJECTED
VALUE session_of(Admission): Session
VALUE handler(Admission): Service
VALUE admission_time(Admission): Time
VALUE outcome(Admission): Decision
VALUE expiry(Session): Time
VALUE horizon(Session): Time
VALUE removal_time(Removal): Time
PREDICATE finishes(Event, Admission)
PREDICATE removes(Removal, Session)
PREDICATE runs_throughout(Session, Time, Time)
PREDICATE clock_available_throughout(Session, Time, Time)
ACTION finish(Service, Admission)

RULE C09_R1:
  FOR ALL admission IN Admission:
    IF admission_time(admission) >= expiry(session_of(admission)):
      MUST outcome(admission) = REJECTED
    IF (admission_time(admission) < expiry(session_of(admission)) AND outcome(admission) = ADMITTED):
      handler(admission) MAY finish(admission)

RULE C09_R2:
  FOR ALL session IN Session:
    IF horizon(session) >= advance(expiry(session), 30 seconds):
      IF (runs_throughout(session, expiry(session), advance(expiry(session), 30 seconds)) AND clock_available_throughout(session, expiry(session), advance(expiry(session), 30 seconds))):
        MUST EXISTS removal IN Removal (removes(removal, session) AND removal_time(removal) >= expiry(session) AND removal_time(removal) <= advance(expiry(session), 30 seconds))
```

| Proposition | Mapping and limit |
| --- | --- |
| P1 | R1 uses exact actual admission_time, with explicit named clock basis and no arrival/finish substitution. Unknown decision time is unresolved, not a default comparison. |
| P2 | R1 rejects equality and later; earlier time does not impose an admission obligation or grant other gates' permission. |
| P3 | R1 grants local MAY finish for actual previously admitted request; no cancellation or progress rule inferred. Completion may be after E, or not observed. |
| P4 | R2 inclusive bound with exact advance and full continuous conditions; require actual removal at or before the deadline in a matured complete applicable scope. **Pending/inconclusive/known false premise are separate evidence states**; the guard does not certify progress or clock availability. |

Discriminators: E is rejected; a request arriving before E but actually admitted after E cannot escape rejection. Earlier admission may finish after expiration and does not require finishing. E+30 exactly satisfies removal bound; E+30 plus even a fractional second fails in the applicable mature scope. Before D a missing removal is pending; verified outage makes conditional deadline not applicable, unknown clock/continuity/coverage cannot establish it. No arbitrary time rounding. The rule only constrains elapsed time if reliable actual time coordinates and complete interval observations are supplied; it does not assure the system terminates, a clock progresses, or recovery completes. If time is unavailable inside an admission decision, the source does not specify that separate fail-closed behavior; report unresolved rather than invent admission permission.

## Invalid, unsupported and meaning-changing examples

These are author classifications, not executed syntax tests.

| Contrast / fragment | Classification / discriminating meaning |
| --- | --- |
| `MUST before(invocation(claim), response(claim))` alone | Valid but insufficient for atomic compare/update or success. |
| `MUST EXACTLY 1 claim IN Claim (outcome(claim) = WON)` alone | Valid but insufficient: wrong owner, split check and update or temporary two owners can escape. |
| `ATOMIC claim` or `DURABLE commit` as undeclared reserved syntax | Unsupported; a label cannot establish the intended semantic property. |
| Group separate exposed compare/assignment into one Event to certify atomicity | Inadequate observation model; no proof of real boundary. |
| Count duplicate items by payload or deduplicated request IDs | Changes multiplicity semantics; actual two items can pass. |
| Acknowledge based on volatile memory; compare only final count after retry | Weaker than actual prior durable effect and exact receipt; loses P1/P3. |
| Treat no ACK as no commit | Incorrect; crash after commit before response is a valid discriminator. |
| `MUST advance(expiry(session), 30) = horizon(session)` | Type error: duration expects Seconds, not Integer; equality also is not a deadline bound. |
| `MUST admission_time(admission) <= 30 seconds` | Type error: Time versus Seconds. |
| `advance(expiry(session), -30 seconds)` or `30.5 seconds` | Invalid K2 literal form; exact rational values can be supplied via typed domain functions, not these literals. |
| `FOR ALL time IN Time:` | Invalid entity quantifier domain; Time is a value type. |
| Use two unrelated clock origins in one Time comparison | Unresolved/invalid semantic basis; do not compare clock coordinates by magnitude. |
| Admission guard `>` instead of `>=` | Wrong at exact expiry. |
| Deadline `<` instead of `<=`, or rounded integer seconds | Rejects exact boundary or permits slightly late removal. |
| Assume continuity from two endpoint samples or absence of an outage log | Inadequate complete interval coverage. |
| Treat known outage, unknown continuity, or pending interval as PASS | Incorrect evidence status; condition not applicable, inconclusive, or pending respectively. |

## Executed finite semantic probes

[Companion JavaScript](k2-probe.mjs) manually implements selected interpretations of the three case fragments against explicitly specified expected outcomes within the same author assessment. The probe function was executed in a JavaScript runtime during authoring. Re-run via `node research/evaluations/k2-probe.mjs` (no dependencies). Exit nonzero on any expected-row mismatch or undistinguished listed mutant.

| Case | Expected rows matched | Deliberately incorrect alternatives distinguished |
| --- | ---: | ---: |
| C07 | 11/11 | 5/5 |
| C08 | 19/19 | 12/12 |
| C09 | 14/14 | 11/11 |
| **Total** | **44/44** | **28/28** |

C07 fixtures supply actual invocation/reply/assignment event order and owner boundary values; legitimate indivisible compare/assign is an explicitly supplied observation, not inferred from the trace. It includes overlap, preliminary reads, separate authoritative check, both WON, wrong owner, no assignment, temporary dual ownership and late assignment. C08 fixtures supply actual committed record/item state and recovered state independently from the verdict checker, with stable logical keys and exact strings. Commit event fixtures model combined durable logical record/item append; an enqueue outside commit is a separate occurrence, including an invalid temporary duplicate. The probe's boolean/record representation does not itself implement persistence, and exact comparisons of fixture membership assume distinct logical keys. It exercises prior commit/ACK, both crash placements, correct/incorrect receipts, different ID substitution, misbound stored ID, conflicting terminal responses, failure to reconstruct record/item, partial commit, conflict writes and apparent endpoint equality. C09 fixtures use integer thousandths of a second as exact rational coordinates, not floating-point or rounded integral seconds, and combine service/clock continuity into one review datum; gate and deadline observation results are separate. A composite wrong alternative can be distinguished by more than one case; counts are not observed real defect rates. The script is an intentionally hand-encoded finite interpretation, not a general evaluator of the grammar, a model checker, actual atomic/durable execution, empirical human/agent benchmark or independent review. All expected rows and alternatives are author-authored and can share inaccuracies.

## Earlier probes and decision gate

The merged K0 probe function (blob `006c06bffa990f642a0418290e85495fd78a0d63`) was separately re-executed: 44/44 expected rows and 17/17 wrong alternatives distinguished. The merged K1 probe function (blob `d2f68e0cf725ab6aabecea6f347ac28f8094aead`) was separately re-executed: 48/48 and 19/19. These are finite hand-encoded regression observations, not grammar compatibility or independent review.

The remaining D2 work should consolidate rather than proliferate profiles: pressure-test C12 identity-at-mutation and C16 migration against these observation/persistence conventions; evaluate structural completeness, glossary precision, readable formula grouping and scope metadata with proposition-level review. Distinguish semantics that require external authority/formal models from syntax that can be deterministically checked. Decide a bounded initial supported subset and explicitly defer unsupported constructs (including general concurrency/fairness, cross-clock/distributed ordering, SHOULD deviations, provenance and authority resolution) before D3 parser or integration work. Do not promote these examples to the normative standard without review and evidence.
