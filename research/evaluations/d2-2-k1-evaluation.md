# D2.2 — K1 trace case exercise and finite semantic probes

**Status:** Implementer assessment, not independent review or language conformance.  
**Authority:** [D1 corpus](../corpus/d1-reference-corpus.md) remains the reference; [K1](../../design/kernel-k1.md) is the proposed trace profile extending [K0](../../design/kernel-k0.md). The baseline and candidate share the glossary. No normative decision changes the corpus.

## C01 — Validation before effect

**Scope and glossary:** One completed upload attempt, from receipt through all attributable document-store effects and its final response, including any effects that occur after an erroneously early response. Upload is the single request entity; complete trace includes every relevant write attempt, actual store mutation (including undo or same-value writes), authoritative validation completion, logical write outcome and final response. No unrelated store mutations in this isolated request case. verdict(upload) is the authoritative valid/invalid validation result, represented by VALID and INVALID_VERDICT (the latter is not the response literal); validates(event,upload) means that result has actually been established at that event, not an anticipated value. The scope models determinate final validation; inconsistent or unavailable validation requires an additional rule. attempts_write and mutates identify actual attempts and mutations for the upload. write_succeeded and write_failed denote the logical successful/failed document-store write outcome; they may coincide with a write event. responds(event,upload,code) identifies the actual final response with that code. The final response is the single logical result, not an arbitrary log message. image(snapshot) is the complete exact relevant store image represented as a lossless canonical Text value for this synthetic domain, not a hash, record count, or implementation encoding requirement. Observations include undo events.

**Controlled prose baseline:** Validate each request before any store write. If invalid, return INVALID and do not write or mutate the store. If valid and the write succeeds, return ACCEPTED after success; never return ACCEPTED without prior successful write and valid result. If the write fails, return ERROR and leave the store unchanged relative to its initial image.

```cspe-k1
TYPE Upload ENTITY
TYPE Verdict ENUM VALID, INVALID_VERDICT
TYPE Result ENUM ACCEPTED, INVALID, ERROR
VALUE verdict(Upload): Verdict
VALUE image(Snapshot): Text
PREDICATE validates(Event, Upload)
PREDICATE attempts_write(Event, Upload)
PREDICATE mutates(Event, Upload)
PREDICATE write_succeeded(Event, Upload)
PREDICATE write_failed(Event, Upload)
PREDICATE responds(Event, Upload, Result)

RULE C01_R1:
  FOR ALL upload IN Upload:
    MUST EXISTS validation IN Event (validates(validation, upload))
    FOR ALL event IN Event:
      IF (attempts_write(event, upload) OR mutates(event, upload)):
        MUST EXISTS validation IN Event (validates(validation, upload) AND before(validation, event))

RULE C01_R2:
  FOR ALL upload IN Upload:
    IF verdict(upload) = INVALID_VERDICT:
      MUST EXISTS reply IN Event (responds(reply, upload, INVALID))
      MUST NOT EXISTS event IN Event (attempts_write(event, upload) OR mutates(event, upload))
      MUST image(FINAL) = image(INITIAL)

RULE C01_R3:
  FOR ALL upload IN Upload:
    FOR ALL event IN Event:
      IF (verdict(upload) = VALID AND write_succeeded(event, upload)):
        MUST EXISTS reply IN Event (responds(reply, upload, ACCEPTED) AND before(event, reply))
      IF responds(event, upload, ACCEPTED):
        MUST verdict(upload) = VALID
        MUST EXISTS success IN Event (write_succeeded(success, upload) AND before(success, event))

RULE C01_R4:
  FOR ALL upload IN Upload:
    IF EXISTS failure IN Event (write_failed(failure, upload)):
      MUST EXISTS reply IN Event (responds(reply, upload, ERROR))
      MUST image(FINAL) = image(INITIAL)
```

The validation label INVALID_VERDICT names a domain status; the response enum preserves the corpus literal INVALID exactly. K0 enum members share a fragment namespace, so distinct status and response names prevent collision. Evaluate qualified enum names in later vocabulary design if needed; do not rewrite source literals.

| Proposition | Mapping |
| --- | --- |
| P1 | R1 requires actual validation existence and strict precedence for every write attempt or actual mutation; no inference from mere existence. |
| P2 | R2 requires the exact source INVALID response, forbids attempts and mutations, and requires equal complete endpoint state. A write-then-undo or a same-value write still violates this requirement. |
| P3 | R3 requires valid successful writes to precede ACCEPTED and rules out ACCEPTED without an earlier success. |
| P4 | R4 requires ERROR on failed write and unchanged final store, not no transient mutation. The source does not state a separate strict ordering requirement for ERROR; the fragment does not invent one. |

**Boundary:** This is a completed, isolated request exercise. It does not require a response or write for every possible nonterminating execution, model concurrent requests, distinguish crash recovery, or impose a number of write attempts. The logical final response's uniqueness is a domain definition, not a general event-count property. R4 compares the image at the declared final observation boundary, not necessarily at the earlier ERROR response boundary. If the source requires unchanged state at the response itself, failed-write atomicity or ERROR strictly after failure, obtain an explicit decision; do not infer any of these from rollback or R4. P2 and P4 use distinct effect constraints.

## C04 — Versioned decoding and exact source retention

**Scope and glossary:** One completed import evaluation, with immutable source envelope version, payload version, raw numeric amount and source ID. Import, Importer, EnvelopeDecode, PayloadDecode and Publication are identity-bearing domains of actual requests, responsible actors, performed logical decode results and actual publication occurrences; handler(input) denotes the responsible importer. Each decode/publication relation attaches actual instances to their source import, not intended or mock results. Versions here are Integer values; missing/noninteger/malformed version fields are outside this numeric-version exercise. Admission through this version policy is the local action admit, witnessed exactly by existence of admitted(event,input) identifying actual crossing of the version gate by handler(input), not just publication. rejects(event,input) identifies actual refusal. Publication instances include every actual published record in scope, including an erroneous premature record. A published record's exact original ID and versions are observed at publication.

Amount is an exact value record of numerator/denominator in unique reduced rational form (positive denominator, gcd reduction, zero as 0/1). whole_units(n) returns normalized n/1; hundredths(n) returns normalized n/100. These are explicitly defined domain mathematical functions, not new K1 arithmetic operators or requirements on physical storage. decoded_amount returns the corresponding exact value actually decoded; no rounding or outer-version-based reinterpretation. The raw value is Integer in this example, matching the corpus's numeric version/amount cases.

**Controlled prose baseline:** The version gate allows precisely (1,1), (2,1), (2,2). Reject every other pair and publish no record. For supported pairs, select each decoder by its own source version. Decode payload-1 raw amounts as whole units and payload-2 amounts as hundredths. If a record is published, actual decoding must have taken place and the record must retain its exact source ID and both original versions. Supported pairs do not mandate publication irrespective of other gates or failures.

```cspe-k1
TYPE Import ENTITY
TYPE Importer ENTITY
TYPE EnvelopeDecode ENTITY
TYPE PayloadDecode ENTITY
TYPE Publication ENTITY
TYPE Amount RECORD numerator: Integer, denominator: Integer
VALUE handler(Import): Importer
VALUE envelope_version(Import): Integer
VALUE payload_version(Import): Integer
VALUE raw_amount(Import): Integer
VALUE source_id(Import): Text
VALUE whole_units(Integer): Amount
VALUE hundredths(Integer): Amount
PREDICATE envelope_decoded(Import, EnvelopeDecode)
PREDICATE payload_decoded(Import, PayloadDecode)
VALUE envelope_decoder(EnvelopeDecode): Integer
VALUE payload_decoder(PayloadDecode): Integer
VALUE decoded_amount(PayloadDecode): Amount
PREDICATE published(Import, Publication)
VALUE published_id(Publication): Text
VALUE published_envelope(Publication): Integer
VALUE published_payload(Publication): Integer
PREDICATE admitted(Event, Import)
PREDICATE rejects(Event, Import)
ACTION admit(Importer, Import)

RULE C04_R1:
  FOR ALL input IN Import:
    IF ((envelope_version(input) = 1 AND payload_version(input) = 1) OR (envelope_version(input) = 2 AND (payload_version(input) = 1 OR payload_version(input) = 2))):
      handler(input) MAY admit(input)
      FOR ALL decode IN EnvelopeDecode:
        IF envelope_decoded(input, decode):
          MUST envelope_decoder(decode) = envelope_version(input)
      FOR ALL decode IN PayloadDecode:
        IF payload_decoded(input, decode):
          MUST payload_decoder(decode) = payload_version(input)
          IF payload_version(input) = 1:
            MUST decoded_amount(decode) = whole_units(raw_amount(input))
          ELSE:
            MUST decoded_amount(decode) = hundredths(raw_amount(input))
      FOR ALL publication IN Publication:
        IF published(input, publication):
          MUST EXISTS envelope IN EnvelopeDecode (envelope_decoded(input, envelope))
          MUST EXISTS payload IN PayloadDecode (payload_decoded(input, payload))
          MUST published_id(publication) = source_id(input)
          MUST published_envelope(publication) = envelope_version(input)
          MUST published_payload(publication) = payload_version(input)
    ELSE:
      handler(input) MUST NOT admit(input)
      MUST EXISTS refusal IN Event (rejects(refusal, input))
      MUST NOT EXISTS publication IN Publication (published(input, publication))
```

| Proposition | Mapping |
| --- | --- |
| P1 | R1 covers all integer version pairs with explicit allowed and forbidden policy branches. Unsupported requires actual refusal. Local MAY is not unconditional publication. |
| P2 | All observed decoding results in supported branch select their source version, with exact normalized amount set by inner payload version alone. Publication also requires actual decoder results. No physical encoding mandate. |
| P3 | Each publication's observed original source ID and both versions must equal the import's immutable source attributes. Equal decoded values do not permit source identity substitution. |
| P4 | Unsupported pair prohibits admission and any publication occurrence, not just an empty final store. Refusal must exist. |

**Boundary:** The exercise constrains version policy and completed logical publication outcomes, not decoder implementation internals or the precise relative order of decoding and publication in a supported import. It expresses no durable post-publication retention across subsequent operations; if P3 requires that broader persistence, keep it as an external requirement. It assumes actual decode/publication projections are complete and exact. A supported request may fail another gate without publishing; no unconditional progress obligation. If source needs mandatory decode in every supported but otherwise-failed request, that requirement is not encoded. This narrower scope is intentional. Do not replace the original with the block alone.

## C06 — Initial state, allowed transitions and invariant

**Scope and glossary:** Each trace is a finite lifecycle prefix starting at creation of one ticket, including a zero-event prefix. Every relevant state/recipient/receipt change is represented at a boundary. status(ticket,snapshot) returns the declared lifecycle status. recipient_slot(ticket,snapshot) returns an empty or single-element exact Text sequence representing the absent or present stable recipient identity, not display name; has_recipient is true iff that slot contains its value. has_receipt means the actual send receipt is present at the boundary. The Text value is an exact stable identity representation for this synthetic case. No additional receipt content/immutability rule beyond the source proposition P3. Sent and Cancelled are terminal status values, but unrelated events and same-status unchanged states may still occur.

**Controlled prose baseline:** Start Draft. From Draft the only changes are Ready or Cancelled; from Ready the only changes are Sent or Cancelled. Sent and Cancelled cannot change to another status. At every Sent boundary, require recipient and send receipt. Once Sent, preserve the recipient identity through every subsequent event. The status need not change on each event.

```cspe-k1
TYPE Ticket ENTITY
TYPE Status ENUM DRAFT, READY, SENT, CANCELLED
TYPE RecipientSlot SEQUENCE Text
VALUE status(Ticket, Snapshot): Status
VALUE recipient_slot(Ticket, Snapshot): RecipientSlot
PREDICATE has_recipient(Ticket, Snapshot)
PREDICATE has_receipt(Ticket, Snapshot)

RULE C06_R1:
  FOR ALL ticket IN Ticket:
    MUST status(ticket, INITIAL) = DRAFT
    FOR ALL event IN Event:
      IF status(ticket, pre(event)) = DRAFT:
        MUST (status(ticket, post(event)) = DRAFT OR status(ticket, post(event)) = READY OR status(ticket, post(event)) = CANCELLED)
      IF status(ticket, pre(event)) = READY:
        MUST (status(ticket, post(event)) = READY OR status(ticket, post(event)) = SENT OR status(ticket, post(event)) = CANCELLED)
      IF status(ticket, pre(event)) = SENT:
        MUST status(ticket, post(event)) = SENT
        MUST recipient_slot(ticket, post(event)) = recipient_slot(ticket, pre(event))
      IF status(ticket, pre(event)) = CANCELLED:
        MUST status(ticket, post(event)) = CANCELLED

RULE C06_R2:
  FOR ALL ticket IN Ticket:
    FOR ALL snapshot IN Snapshot:
      IF status(ticket, snapshot) = SENT:
        MUST has_recipient(ticket, snapshot)
        MUST has_receipt(ticket, snapshot)
```

| Proposition | Mapping |
| --- | --- |
| P1 | R1 INITIAL status explicitly Draft, including empty history. |
| P2 | R1 per-pre-state cases constrain all post-state statuses; no missing branch because enum exhaustive. Same state permitted. |
| P3 | R2 checks *every* Sent boundary, including first entry. R1 for Sent pre-state compares exact recipient value before/after every event; presence alone is insufficient. |
| P4 | R1 Cancelled pre-state forces Cancelled post-state, so no outgoing status change. |

This is an invariant/transition constraint over all in-scope prefixes, not an assertion that a ticket eventually reaches Sent. A trace without required receipt at entry to Sent cannot pass merely because a later step adds one. K1 does not require atomic implementation of receipt and state change beyond the defined observable boundaries; physical crash/interleaving guarantees would be additional.

## C10 — Revisit gate timing

**Scope and glossary:** One completed batch gate evaluation, with immutable actual record count and exact encoded request size including its header. Same values and local process permission as K0. A check event means the size/count policy conclusion has actually been established for the exact request (possibly from previously computed authoritative facts), not necessarily a distinct expensive computation. processes(event,request) means any per-record processing attributable to that request; rejects(event,request) is the actual refusal. The action process is witnessed by existence of a processes occurrence, with handler(request) its responsible importer. This is a gate/processing trace, not a guarantee of eventually processing permitted requests.

**Controlled prose baseline:** Under this gate allow proceeding only when count is 1–100 inclusive and total encoded bytes at most 1,048,576. For violations require refusal and no per-record work. Before any per-record processing, establish the actual gate conclusion for the request. The last sentence makes the intended gate precedence explicit: it is a proposed elaboration of the source's rejection-before-processing wording, not a separately approved requirement about every valid execution.

```cspe-k1
TYPE Request ENTITY
TYPE Importer ENTITY
VALUE handler(Request): Importer
VALUE record_count(Request): Integer
VALUE encoded_size(Request): Bytes
PREDICATE checked(Event, Request)
PREDICATE processes(Event, Request)
PREDICATE rejects(Event, Request)
ACTION process(Importer, Request)

RULE C10_R1:
  FOR ALL request IN Request:
    IF (record_count(request) >= 1 AND record_count(request) <= 100 AND encoded_size(request) <= 1048576 bytes):
      handler(request) MAY process(request)
    ELSE:
      handler(request) MUST NOT process(request)
      MUST EXISTS refusal IN Event (rejects(refusal, request))
    FOR ALL event IN Event:
      IF processes(event, request):
        MUST EXISTS check IN Event (checked(check, request) AND before(check, event))
```

| Proposition | Mapping |
| --- | --- |
| P1–P3 | Same typed K0 bounds and exact local permission, no unconditional obligation. |
| P4 | Explicit forbidden actual processing and required refusal for invalid request. The final FOR ALL makes gate establishment before any processing distinct from existence after the fact. |

**Boundary:** The additional strict check-before-work clause is an interpretation hypothesis to review; the original corpus P4 specifies rejection before processing records when invalid, not a separately observable check event on every valid execution. K1 needs logically ordered gate establishment observations, not an extra runtime instruction. Invalid requests must not process any records even if later rejected; rule does not require a separate earlier check event for an immediate refusal. Do not promote the additional clause to a source requirement without acceptance.

## Negative examples and plausible misreadings

The following assume relevant case declarations. These are author classifications, not executed parser results.

| Contrast or fragment | Expected classification / consequence |
| --- | --- |
| `MUST EXISTS validation IN Event (validates(validation, upload))` alone | Valid but insufficient for P1: exists even if write happened earlier. |
| `MUST before(event, event)` | Well-typed and unsatisfiable for the bound occurrence; strict order is irreflexive. |
| `MUST before(pre(event), post(event))` | Type error: before expects Event, not Snapshot. |
| `MUST pre(INITIAL) = FINAL` | Type error: pre takes Event. |
| `TYPE Event ENTITY` | Invalid in K1: predefined name redeclaration. |
| `FOR ALL FINAL IN Snapshot:` | Invalid reserved-name binding. |
| `MUST pre(event) = post(event)` | Well-typed but false for any event, even when all state values are equal. |
| `MUST image(INITIAL) = image(FINAL)` in place of no mutation | Valid but weaker: rollback/same-value write may pass. |
| Quantify only FINAL instead of all Snapshot | Valid endpoint assertion, insufficient for lifecycle invariant; late receipt can escape. |
| No event exists; only a universally quantified write guard | Vacuously true, cannot establish validation existence. |
| `MUST before(event, reply)` without binding reply | Invalid free variable. |
| `MUST before(event, reply) <= 30` | Invalid predicate-as-value comparison; K1 has no durations. |
| Two writes collapsed into one observed event to claim atomicity | Structurally possible trace, inadequate evidence for atomicity; not a K1 guarantee. |
| Incomplete trace with no observed prohibited mutation | Inconclusive for absence; not conformance PASS. |

## Executed finite semantic probes

[The companion JavaScript probe](k1-probe.mjs) manually encodes finite interpretations of the case clauses with independently specified expected row values **within the same author assessment**. It uses no parser or K1 evaluator. The function was executed in a JavaScript runtime during authoring. Re-run with `node research/evaluations/k1-probe.mjs` (no dependencies); nonzero exit if any expected row mismatches or listed mutant is not distinguished.

| Case | Expected rows matched | Deliberately incorrect alternatives distinguished |
| --- | ---: | ---: |
| C01 | 13/13 | 5/5 |
| C04 | 13/13 | 6/6 |
| C06 | 13/13 | 5/5 |
| C10 | 9/9 | 3/3 |
| **Total** | **48/48** | **19/19** |

C01 fixture images are exact symbolic state values, not store counts. The probe's symbolic INVALID verdict corresponds to INVALID_VERDICT in the block; write_ok and write_failed model combined write-attempt/outcome occurrences, rollback a mutation. It exercises ordering, same-value write, temporary mutation (including rollback after validation), failed-state preservation, and validation existence. C04 finite fixtures cover known/unknown numeric pairs, separate decoder selection, exact small normalized rational amounts, source retention, publication with no actual decode, unsupported refusal, and permitted no-admission. The arithmetic in the probe is restricted to these small integer fixtures, not a general exact rational implementation. C06 fixtures examine complete boundary prefixes, allowed edges, initial/terminal states, missing/late receipt and changed recipient. C10 checks numeric bounds and actual event order, forbidden processing and optional permission. A deliberately incorrect alternative is "distinguished" if at least one row disagrees. No mutation count is an observed real defect rate.

The probes do not parse the written blocks, check all possible traces, prove trace observation completeness, or independently score human/agent interpretation. The same author produced the grammar, expected outcomes, and hand-encoded interpretations; errors may be shared. The fixtures model the stated scope assumptions, not real software execution. The unchanged K0 probe function was also re-executed from its merged blob (006c06bffa990f642a0418290e85495fd78a0d63), with 44/44 expected rows and 17/17 deliberately incorrect alternatives distinguished. This is a separate hand-encoded regression observation, not automatic K0/K1 grammar compatibility.

## Coverage and handoff

- K1 adds seven predefined names rather than a separate temporal DSL, and reuses K0 guards, binding, explicit modalities and typed exact equality. The choice to retain single-line formulas and explicit pre/post functions is reviewable; long rules increase human reading effort. Compare guarded pre-state rules with a single transition table alternative on the same semantics before adding a new syntax.
- C02 local structural permission remains dependent on explicitly scoped completeness; K1 §6 records the proposed meaning. No global closed-world assumption or grammar-level completeness claim. No unmeasured readability or token gain.
- C01, C04, C06, C10 are the only translations exercised here, under their stated scopes. C04 retains open persistence/temporal details; C10 adds an explicitly marked gate interpretation hypothesis. C01 failure endpoint equality does not imply atomic rollback, and logical trace completeness does not prove progress.
- C07 requires distinguishing competing operations, linearization and actual interleavings. C08 requires commit/durability/crash boundaries and replay identity, not just finite endpoint comparison. C09 requires an explicit time basis, duration and continuity/liveness assumptions. C12 needs identity at mutation boundary with unresolved resolution and race semantics. C16 can use state projections and migration events but durability and partial committed states need explicit definitions. Do not mark those cases as covered by K1.
- Next D2 increment should first review these translations against source propositions and run blind interpretation comparison; settle the C10 strict gate elaboration and version/source-retention scope. Then test the smallest additional concurrency/durability/time constructs against C07/C08/C09 and keep unsupported behavior visible. No normative freeze, parser, harness integration or performance claims.
