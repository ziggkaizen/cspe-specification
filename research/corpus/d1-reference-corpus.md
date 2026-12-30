# D1 reference corpus: synthetic software contracts

**Status:** Candidate discovery corpus, not CSPE syntax or a conformance suite.  
**Origin and rights:** All cases are original fictional software examples authored for this repository and available under its MIT license. Names, values, policies and architectures are artificial.  
**Use:** Treat each case's intended meaning and numbered propositions as the reference for comparison; discriminators are illustrative observations, not an exhaustive test suite. Case IDs remain stable. A changed intended meaning requires an explicit revision rather than silently relabeling an existing case.

## C01 — Validate before effect

**Context:** Document upload. A request contains a document; validation returns valid or invalid.  
**Intended meaning:** Every upload request must be validated before any document-store write. Invalid requests must receive INVALID and leave the store unchanged. Valid requests must receive ACCEPTED only after the document-store write succeeds. Write failure must receive ERROR and leave the store unchanged.

- P1: For each request, validation precedes every document-store write for that request.
- P2: Invalid implies INVALID and no document-store mutation.
- P3: Valid plus successful write implies ACCEPTED after the write.
- P4: Valid plus failed write implies ERROR and unchanged store.

**Incorrect reading:** Writing a temporary row to the document store before validation is acceptable if later removed.  
**Discriminators:** Invalid input with initially empty store: INVALID and zero store writes, not insert-then-delete. Valid input with simulated failed write: ERROR, no document remains. Valid input with successful write: ACCEPTED after write. Temporary memory outside the store is not constrained here.

## C02 — Nested quantification and cardinality

**Context:** An order has zero or more order lines. Each line has an identifier and associated product.  
**Intended meaning:** Each line has exactly one associated product; a product may occur on multiple lines. Line identifiers must be unique within each order. Empty orders are allowed.

- P1: For every line in each order, exactly one product is associated.
- P2: Distinct lines within the same order have distinct identifiers.
- P3: Product reuse across lines and identifier reuse across orders are permitted.
- P4: No lower bound above zero on order line count.

**Incorrect reading:** Each product must appear on exactly one line; line IDs must be globally unique; or an order must contain a line.  
**Discriminators:** Empty order allowed; two distinct lines with same product allowed; duplicate line ID within one order rejected; same line ID in two different orders allowed; zero or two products on one line rejected.

## C03 — Permission, prohibition and precedence

**Context:** Library access. An account has active/inactive status, moderator/member role and suspended/not-suspended status.  
**Intended meaning:** Only an active, non-suspended moderator may delete a comment. The policy permits deletion for all accounts matching those conditions, but does not require any deletion. No other rule grants deletion permission.

- P1: Deletion permission holds exactly when all three conditions hold.
- P2: Suspension blocks permission even with an active moderator role.
- P3: Permission alone imposes no action obligation.

**Incorrect reading:** Moderator OR active suffices; moderators must delete; an active moderator overrides suspension.  
**Discriminators:** Active moderator not suspended: may delete or not. Active suspended moderator: forbidden. Inactive moderator: forbidden. Active non-suspended member: forbidden.

## C04 — Versioned decoding and immutable identity

**Context:** An import envelope has format version 1 or 2 and a separately versioned payload. Envelope 1 permits payload 1; envelope 2 permits payload 1 or 2. Payload 1 interprets amounts as whole units; payload 2 interprets amounts as hundredths of a unit.  
**Intended meaning:** Decode envelope and payload according to their own version fields. Reject an unsupported pair before publishing any imported record. Preserve source envelope and payload versions and source ID in the imported record; do not rewrite them to the latest versions.

- P1: Allowed pairs are (1,1), (2,1), (2,2); all other pairs are rejected.
- P2: Payload version alone determines amount meaning for an allowed pair.
- P3: Published record retains exact source ID and both source versions.
- P4: Unsupported pair implies no published record.

**Incorrect reading:** Any version-2 envelope implies payload-2 units, or unknown versions can fall back to the latest known version.  
**Discriminators:** (2,1, amount=100) means 100 units; (2,2, amount=100) means 1 unit. (1,2) and (2,3) produce no record. Identical payload values under distinct source IDs remain distinct source identities.

## C05 — Prerequisite versus order preference

**Context:** Release work has Schema, API and Help tasks.  
**Intended meaning:** API implementation may start only after the Schema contract is approved. Starting Help after API is preferred but not required; earlier Help is permitted if no shared files change. A completed tracker item is not proof of approval.

- P1: Schema approval is a necessary precondition for starting API.
- P2: Help-after-API is a recommendation; Help-before-API is permitted under the no-shared-file-change condition.
- P3: Issue closure does not establish Schema approval.
- P4: No claim that Schema approval alone grants every other project permission.

**Incorrect reading:** All tasks must execute serially, or tracker closure permits API despite missing approval.  
**Discriminators:** Schema task closed, no approval: API start blocked. Schema approval recorded: this prerequisite satisfied. Help begins earlier with disjoint files: permitted by this rule. Help earlier touching shared files: not permitted by this exception.

## C06 — Lifecycle and invariant

**Context:** A delivery ticket has state Draft, Ready, Sent or Cancelled. Initially Draft.  
**Intended meaning:** Only Draft-to-Ready, Draft-to-Cancelled, Ready-to-Sent, Ready-to-Cancelled are permitted state changes. All Sent tickets have an immutable recipient and send receipt; Cancelled tickets never become Sent.

- P1: Initial state Draft.
- P2: Only the named directed state changes are allowed; unchanged state is not a transition to a different state.
- P3: Every reachable Sent state includes a recipient and receipt; recipient cannot change after entry to Sent.
- P4: Cancelled has no outgoing state change.

**Incorrect reading:** Draft can go directly to Sent with a receipt; Cancelled can be reopened; receipt may be added in a later committed state.  
**Discriminators:** Draft-to-Sent rejected. Ready-to-Sent without receipt rejected. Sent recipient edit rejected. Cancelled-to-Ready rejected. Ready-to-Sent with receipt and recipient allowed.

## C07 — Concurrent claim and atomicity

**Context:** One free machine slot; workers A and B request exclusive claims concurrently. Each claim returns WON or BUSY. No release occurs during the two requests.  
**Intended meaning:** A successful claim atomically changes slot owner from none to the requesting worker. With both requests completed, exactly one receives WON and owns the slot; the other receives BUSY. No observable state exposes two owners.

- P1: Successful claim compares current owner and changes ownership as one indivisible observable operation.
- P2: Completed competing requests with initially free slot and no release yield exactly one WON.
- P3: The other result is BUSY; final owner matches the winner.
- P4: At all observable states at most one owner exists.

**Incorrect reading:** Two separate read-then-write steps suffice because each worker checked availability.  
**Discriminators:** Schedule both reads before either write: both WON is forbidden, even if later write overwrites first. Schedule A winning then B: A WON, B BUSY, A remains owner; reverse likewise. No claim about completion under arbitrary scheduler starvation.

## C08 — Durable effects, crash and idempotency

**Context:** A queue service accepts a command with unique request ID and immutable payload. Its durable record (including receipt) and enqueue operation form one recoverable logical effect. No queue consumption or removal occurs during the observed scenarios.  
**Intended meaning:** After a successful acknowledgment, crash/restart must recover exactly one durable queue item for the ID. After commit, a retry using the same ID and payload returns the previous receipt without a second item; a retry with the same ID and different payload yields CONFLICT and no change. Before acknowledgment a crash may leave zero or one committed item, and retry must converge to one for that command.

- P1: Success acknowledgment follows durable commit.
- P2: Acknowledged command survives crash/restart with exactly one queue item for its ID.
- P3: Retry of a committed ID with the same payload returns the stored receipt with no additional item.
- P4: Retry of a committed ID with a different payload rejects without mutation.
- P5: Unacknowledged crash admits zero or one committed effect, never two; eventual successful retry establishes one.

**Incorrect reading:** In-memory success receipt is sufficient; each transport retry creates an item; a failed acknowledgment proves no commit.  
**Discriminators:** Crash after commit before response, retry same payload: one item and committed receipt. Crash after success response: one recovered item. Retry conflicting payload: CONFLICT, unchanged original. Scope excludes loss of the durable storage medium.

## C09 — Temporal obligation and boundary

**Context:** A session expires at timestamp E, measured by a trusted monotonic clock in seconds.  
**Intended meaning:** At or after E, the service must reject new requests using that session. Requests admitted before E may finish. Once expiration occurs, the session must be removed within 30 seconds provided the service runs continuously and its clock remains available throughout that interval.

- P1: Admission uses request-admission time t, not request-start or finish time.
- P2: t >= E implies reject; t < E does not require rejection under this expiry rule.
- P3: Already admitted requests are permitted to finish after E; no mandatory cancellation.
- P4: Under stated continuity assumptions, removal occurs no later than E+30.

**Incorrect reading:** Equal timestamp still valid, existing work must terminate at E, or removal has no deadline.  
**Discriminators:** t=E rejected; t=E-1 admitted under expiry rule and finishing E+5 permitted. Removal exactly E+30 satisfies bound; removal E+31 violates it when assumptions hold. Service outage excludes that interval from P4's guarantee; another rule would be needed for recovery timing.

## C10 — Units, inequalities and resource scope

**Context:** A batch importer handles at most 100 records and a total encoded request size limit of 1,048,576 bytes, including its header. Empty requests are prohibited.  
**Intended meaning:** Import may proceed under this size/count policy exactly when 1 <= record count <= 100 and total bytes <= 1,048,576. Reject any violation before processing records.

- P1: Count range includes both endpoints and excludes zero.
- P2: Size uses bytes of the complete encoded request, header included.
- P3: Both bounds must hold.
- P4: Any violation rejects before per-record processing.

**Incorrect reading:** Limit excludes header; one bound can compensate for the other; 1 MB decimal substituted for exact limit.  
**Discriminators:** 100 records of total 1,048,576 bytes pass this policy; 101 records or 1,048,577 bytes reject; a 1,010,000-byte request with one record passes size; zero records reject even with tiny size. No general admission permission implied beyond this policy.

## C11 — Ordered semantic equality

**Context:** A message transform returns a sequence of pairs (message_id, outcome). A refactor changes internal memory usage.  
**Intended meaning:** For every supported input, the refactor must preserve the exact sequence of output pairs, including order, multiplicity and outcome values. Resource improvement does not excuse changed output.

- P1: Universal comparison over supported inputs against named reference behavior.
- P2: Equality is ordered sequence equality of complete pairs, not count, set or ID-only equality.
- P3: Duplicates retain multiplicity and position.
- P4: Resource improvement is not an exception.

**Incorrect reading:** The same count or set of IDs establishes equivalence.  
**Discriminators:** Reference [(a,OK),(b,FAIL),(a,OK)]; reordering, dropping duplicate, changing FAIL to OK all fail. Exact sequence passes this observable equivalence check. A finite test sample is not a universal proof.

## C12 — Identity, aliases and authorization

**Context:** A configuration service writes only to resources with a verified stable resource ID and an owner grant for that ID. Paths and display names can alias resources. Authorization must attach to the resolved target at mutation time; unknown identity is not authorized.  
**Intended meaning:** Every write requires verified target identity and current grant for that same identity. If resolution fails, or the target resolves to a different ID after the check, reject rather than writing to an unverified target. A matching name alone never grants authority.

- P1: Each write target must have verified stable ID at the mutation boundary.
- P2: A current grant must match that ID.
- P3: Unresolved identity or change to a different target ID before write implies rejection.
- P4: Display-name equality is not identity equality.

**Incorrect reading:** Authorization by path prefix or by previously checked name suffices.  
**Discriminators:** Alias resolves to authorized same ID: identity condition satisfied. Same display name on different ID: not authorized. Target ID changed after check: reject. Unknown resolution: reject, no write.

## C13 — Source authority and effective version

**Context:** A repository stores a versioned governing contract. A generated quick reference, explanatory note and test suite refer to it. Contract revision R2 replaces R1 for work starting after R2 approval; an explicitly pinned recovery operation retains R1.  
**Intended meaning:** Follow the applicable approved contract version. Derived artifacts may clarify, but cannot override the governing text. Report unresolved conflicts before acting on affected requirements.

- P1: R2 applies to new work after its approval; explicit recovery pin selects R1 for that operation.
- P2: A generated view, narrative or test does not obtain new rule-making authority.
- P3: Conflict between applicable authority and a derived artifact blocks affected work pending resolution.
- P4: Newer creation time alone does not select effective authority.

**Incorrect reading:** A green test or updated summary silently supersedes the approved rule.  
**Discriminators:** New operation plus stale R1 quick reference: resolve inconsistency, do not follow reference. Pinned recovery: use R1, not R2 by recency. R2 not yet approved: this rule does not activate it.

## C14 — Evidence versus guarantee

**Context:** An algorithm produces a checksum. A trial covers 20 fixed distinct inputs and compares each exact result to reference revision V. A reviewer must assess these claims.  
**Intended meaning:** Claim observed equality only for this corpus at the tested revision. Retain exact paired input/results and reference identity. A broader all-input equivalence claim requires separate justification.

- P1: Record input identity, candidate result, reference result and exact tested revisions for each of 20 inputs.
- P2: Equality claim for the corpus requires matching result for every distinct specified input.
- P3: Passing observations support bounded scope only.
- P4: Generalization beyond that scope requires additional justification, not merely a count.

**Incorrect reading:** 20 successful test executions on any input prove every supported input equivalent.  
**Discriminators:** Twenty repeated identical inputs do not satisfy the distinct corpus. One missing or differing pair fails observed corpus equality. All original pairs equal: scoped claim supported; universal equivalence still not established.

## C15 — Architecture boundary and directed dependencies

**Context:** Presentation module P, application service A and storage adapter S. A dependency here means a direct static import. P may call A through its public interface; A may use S. P must not import S directly; transitive use through A is allowed.  
**Intended meaning:** Preserve the named direction and scope of the direct-import restriction; no restriction on runtime communication beyond the specified interfaces follows from this rule.

- P1: P is permitted to import A's public interface.
- P2: A is permitted to import S.
- P3: P directly importing S is forbidden.
- P4: P-to-A-to-S transitive dependency is permitted.

**Incorrect reading:** P cannot depend transitively on S or storage may directly import P because the diagram is undirected.  
**Discriminators:** Direct P->S fails. P->A public interface and A->S passes this restriction. A storage-to-presentation edge is not established as permitted or forbidden by this rule; separate authority needed.

## C16 — Migration and backward compatibility

**Context:** A settings store with schema V1 contains name and locale. V2 adds theme. Existing V1 settings migrate to V2 with theme = system. V2 migration is explicit; the read API supports both prior to migration.  
**Intended meaning:** Reading V1 must not mutate it; explicit migration preserves name and locale, adds the default theme and commits an entire V2 record. On failure the original V1 record remains. Repeating migration on V2 makes no change.

- P1: V1/V2 read supported; reading is non-mutating.
- P2: Explicit migration V1-to-V2 preserves name and locale, sets theme=system, commits complete V2.
- P3: Failure retains unchanged V1; no durable partial V2.
- P4: Repeat on already-V2 leaves record unchanged, including user-selected theme.

**Incorrect reading:** Reading automatically upgrades; every migration resets a V2 theme; partial V2 may persist on failure.  
**Discriminators:** V1 read: original bytes unchanged. Fail after staging: V1 retained. V1 migrate: values preserved plus default theme. Repeat on V2 theme=dark: remains dark.

## C17 — Unknown, false and incomplete observation

**Context:** Admission checker returns ALLOWED, DENIED or UNKNOWN because a policy service may be unavailable.  
**Intended meaning:** Start an export only if checker returns ALLOWED. Both DENIED and UNKNOWN block export, but return distinct diagnostic values POLICY_DENIED and POLICY_UNAVAILABLE respectively. An unavailable policy does not establish that the user lacks permission.

- P1: ALLOWED is necessary to start export.
- P2: DENIED blocks export with POLICY_DENIED.
- P3: UNKNOWN blocks export with POLICY_UNAVAILABLE.
- P4: UNKNOWN is not a finding of DENIED.

**Incorrect reading:** Treat no known denial as permission, or collapse UNKNOWN into a false finding.  
**Discriminators:** Service unreachable: no export, POLICY_UNAVAILABLE. Explicit denial: no export, POLICY_DENIED. ALLOWED satisfies policy gate; other export conditions are outside this case.

## C18 — Output completeness and partial failure

**Context:** A manifest request identifies a set of files. Result contains one checksum entry per requested file.  
**Intended meaning:** Return SUCCESS only if every requested file was read and its checksum calculated. If any file cannot be read or its checksum cannot be calculated, return FAILED with the IDs for all failed files; optional partial diagnostic checksums must not be labeled as a successful complete manifest. Empty request returns SUCCESS with empty manifest.

- P1: SUCCESS iff each requested file has exactly one entry derived from a successful read and calculation and the manifest has no extra entries. An implementation must return FAILED rather than present any incomplete or otherwise incorrect result as SUCCESS.
- P2: An unreadable file or failed checksum calculation implies FAILED and explicit IDs of all failed files.
- P3: Partial diagnostics are distinct from successful manifest output.
- P4: Empty request is valid and yields an empty successful manifest.

**Incorrect reading:** Return SUCCESS for accessible subset, silently omit inaccessible files, or treat empty as failure.  
**Discriminators:** Three requested files, two accessible: FAILED with third ID; diagnostic entries may exist but no success. All three accessible with correct entries: SUCCESS; checksum calculation fails for one: FAILED with that ID. Empty: SUCCESS with no entries.

## C19 — Data projection and privacy scope

**Context:** A participant record has public pseudonym, age range, restricted email and internal person ID. A published summary is visible to unauthenticated readers.  
**Intended meaning:** Publish exactly pseudonym and age range for each consenting participant; never publish email or internal ID in that summary, including nested metadata. Non-consenting participants produce no summary record.

- P1: Publication requires consent for each participant.
- P2: Published record contains exactly the two allowed fields.
- P3: Restricted fields forbidden throughout the published record, including nested metadata.
- P4: Non-consenting participant produces no record.

**Incorrect reading:** Hidden UI field or embedded metadata is acceptable; consent for one participant authorizes others.  
**Discriminators:** Consenting participant with allowed two fields: passes this policy. Restricted email in nested metadata: fails. Non-consenting participant with pseudonym only: fails. No consent record: this policy's consent prerequisite is not satisfied.

## Coverage notes

The cases cover request behavior, relationships, version and identity, permission, dependencies, state, concurrency, durability, temporal constraints, resource units, semantic equality, source authority, bounded evidence, architecture, compatibility, uncertainty, partial results and data disclosure. They are deliberately small, with some interactions inside cases. They do not establish completeness for all software domains. The discovery report identifies further corpus expansion and evaluation work.
