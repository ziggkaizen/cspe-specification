# Controlled Software Primitive English (CSPE)

**Language design proposal v0.1**  
**Status:** Proposed; not a normative release  
**Date:** 2026-12-30  
**Target:** An independent open standard for software requirements and agent collaboration

## 1. Objective

Express complex software semantics through simple, composable and explicitly defined language primitives.

Optimize the complete development process in this order:

1. Preserve intended meaning and authority.
2. Make the meaning accessible to humans and agents.
3. Reduce incorrect implementation and verification.
4. Reduce total reading, writing, reasoning and correction effort.
5. Reduce token use where doing so does not violate the preceding objectives.

CSPE should remain usable as plain Markdown without proprietary software. A parser or machine-readable view may later support validation. Neither a parser nor an AI interpretation replaces the governing contract.

The proposed project uses original specifications, examples and implementations under MIT. Referenced third-party works retain their own rights. This proposal does not reproduce external vocabularies, grammars or code.

## 2. Research synthesis

| Source | Design input | Limit or distinction |
| --- | --- | --- |
| ASD-STE100 | Consistent terms and manageable sentence complexity | Do not reproduce or claim compliance with the dictionary; its domain and objective differ. |
| EARS | Predictable condition/outcome requirement forms | A pattern alone does not establish a complete contract. |
| Attempto Controlled English (ACE) | Restricted grammar, explicit interpretation rules, scoped references | An accepted parse can still differ from intended human meaning. Define CSPE semantics explicitly. |
| SBVR | Concepts, relations and normative modality | Adopt the separation of definitions and rules, not the whole metamodel. |
| Gherkin | Initial state, event and expected result | Example scenarios do not establish universal requirements. |
| Natural Semantic Metalanguage (NSM) | Compositional semantic primitives | A linguistic theory of universal meaning does not determine a sufficient software vocabulary. |
| Basic English | Small controlled general vocabulary | A small lexicon must not force imprecise circumlocution of technical concepts. |
| Toki Pona | Composing concepts from a small base | Broad meanings and context dependence conflict with strict requirement semantics. |
| E-Prime | Explicit agency and avoiding ambiguous copulas | Do not replace exact identity, type membership or state predicates with misleading active verbs. |
| Information Mapping | Information organized into labeled modular units | Use only block types with distinct semantics and a practical need. |
| Markdown/Python | Readable layout, indentation and references | Indentation must have documented meaning and scope to be machine-readable. |
| TOON | Low-noise representations and tabular repeated data | A serialization format is not a requirements language; savings depend on data shape. |
| LLMLingua | Empirical investigation of token relevance | Its compression method and datasets do not establish lossless requirement compression. |
| Alloy | Explicit sets, relations, cardinality, constraints and counterexamples | CSPE does not inherit formal analysis unless a defined mapping and model exist. |
| TLA+/PlusCal | States, transitions, temporal properties and concurrency | CSPE must not imply atomicity, fairness or verified concurrency from formatting alone. |
| C4/Structurizr | Named, scoped components and relations | Architecture diagrams can be derived views; they do not automatically define behavior. |
| BCP 14 | Normative modalities | Specify use of reserved keywords and their scope. |

## 3. Proposed architecture

### 3.1 One canonical language; multiple views

- Keep a single authoritative requirement, concept or relationship per responsibility and version.
- Embed normative CSPE blocks within ordinary Markdown.
- Mark explanatory prose, rationale, examples and evidence as non-normative unless a governing source explicitly defines a binding role.
- Generate alternative views, such as expanded prose, diagrams, structured records or an abstract syntax tree, from the same source when a reliable transformation exists.
- Track the source version. Do not independently maintain a human and agent contract.
- If an external formal model defines a property, declare the model's authority. Do not silently create duplicate, conflicting authority.

For established projects, CSPE must fit existing source-ownership and review workflows. It may improve the writing convention; it must not create an alternate design or merge authority.

### 3.2 Three vocabulary layers

| Layer | Role |
| --- | --- |
| Reserved grammar | Fixed syntax tokens and operators with one interpretation in their syntactic role. |
| Core vocabulary | Controlled software and logical lemmas with specified senses, argument roles and usage. |
| Domain vocabulary | Explicitly declared project concepts, types, predicates, names, API identifiers, units and literals. |

A target of roughly 200 core lemmas is an exploratory design constraint, not an established optimum. Reserved keywords and symbols are counted separately. Domain vocabulary is extensible. Avoid counting inflected forms as new concepts.

Each core entry should document: canonical lemma, accepted syntactic role, definition, argument roles where relevant, valid example, and confusable alternatives when material.

Illustrative candidate entries, not a frozen dictionary:

| Entry | Proposed distinction |
| --- | --- |
| create | Establish a new entity. Does not imply persistence. |
| read | Obtain an existing value. Does not imply validation. |
| validate | Evaluate a value against named criteria. Does not imply mutation. |
| write | Store a value at a named destination. Does not alone imply durable commit. |
| commit | Make a named prepared change effective at the specified boundary. |
| reject | Refuse a specified input or operation. Define returned result and side effects separately. |
| return | Deliver an explicit operation result. Does not imply storage. |
| retain | Preserve a stated entity, value or relation across a specified boundary. |
| equal | Compare under a named value-equivalence relation. Distinct from identity. |
| own | Hold specified authority for a responsibility. Distinct from access or possession. |

Build the real vocabulary from representative engineering specifications and counterexamples, not by arbitrarily deleting words. Test whether adding a precise word removes more complexity than it introduces. Reject redundant synonyms, not useful distinctions.

### 3.3 Grammar

Candidate rules for normative blocks:

- Use explicit actor, action and affected object, unless an unambiguous block or quantifier binds the actor.
- Avoid passive sentences and unbound pronouns. Permit explicitly bound variables.
- Avoid copulas in action requirements. Represent identity, type and state as explicit predicates or relations. Do not ban grammatical words from quoted material, names or informative prose.
- Omit articles only where reference, cardinality and scope are already explicit. Preserve determiner meaning through names, quantifiers or declared bindings.
- State quantifier domains and distinguish ALL, ANY/existence, NONE, EXACTLY ONE and count constraints.
- Use explicit modality for normative actions: MUST, MUST NOT, SHOULD, MAY.
- Define exact conditions, negation and branch scope.
- Use indentation to delimit block scope. Do not let layout alone imply execution order, atomicity or concurrency.
- Keep logical grouping explicit; use delimiters or nested groups when necessary.
- Preserve exact names, literals, code, values, units, version identifiers, URLs and mathematical notation.

Candidate reserved forms:

| Form | Suggested role |
| --- | --- |
| DEFINE | Define or reference a concept or predicate. |
| REQUIRE | Introduce a normative obligation or prohibition. |
| INVARIANT | Introduce a property over all states in an explicit scope. |
| TRANSITION | Introduce a named state change with stated conditions and result. |
| SCENARIO | Provide a bounded example or test case. |
| GIVEN / WHEN / THEN | Initial context / event / expected result in a scenario. |
| IF / THEN / ELSE | Explicit conditional branch. An absent ELSE imposes no obligation by that clause on the false branch. |
| WHILE | State-conditioned obligation, not an executable loop. |
| FOR ALL / EXISTS | Universal / existential quantification over an explicit domain. |
| AND / OR / NOT | Conjunction / inclusive disjunction / negation; grouping explicit. |
| MUST / MUST NOT / SHOULD / MAY | Required / prohibited / recommended / permitted, with BCP 14 meaning. |
| : | Introduce a definition or block using its declared grammar rule. |
| -> | State-to-state transition only; not sequence, inference or assignment. |
| = / != | Equality / inequality under a declared comparison relation; never assignment. |

Candidate syntax uses uppercase reserved words to distinguish structural meaning. Use regular domain names and exact identifiers. Define precedence and binding before claiming unambiguous parsing.

The initial target can be a restricted Markdown block language, not a general-purpose programming language. A later parser can validate the block structure, symbols, references and defined vocabulary. A valid AST does not prove correct domain semantics, completeness or implementation.

### 3.4 Information types

Proposed role system:

- **Definition:** establish meaning; may be normative.
- **Requirement:** establish required or prohibited outcome.
- **Invariant:** establish a property over a stated scope of states.
- **Transition:** establish allowed, required or prohibited state changes.
- **Structure:** establish components, ownership, containment or relationships.
- **Scenario:** demonstrate one specific expected behavior or counterexample.
- **Rationale:** explain the reason for a decision without adding obligations.
- **Evidence:** identify the observed result, candidate scope, evaluation method and limitation.

A definition or structure may be authoritative when assigned that role. Scenarios cannot silently narrow universal requirements. Evidence cannot change the expected behavior. The distinction between target specification and actual implementation remains essential.

## 4. Illustrative language examples

Examples are original and fictional. The notation below tests the architecture; it is not a frozen grammar or an executable formal specification.

### 4.1 Transactional import

```text
DEFINE Import:
  Request: finite list of Record
  Destination: Collection
  Valid(record): record meets Schema

REQUIRE IMP-01:
  WHEN Importer receives Request:
    FOR ALL record IN Request:
      Importer MUST validate record against Schema
    Importer MUST NOT attempt commit before all validation results exist

REQUIRE IMP-02:
  IF EXISTS record IN Request:
    NOT Valid(record)
  THEN:
    Importer MUST return ValidationError
    Importer MUST NOT change Destination

REQUIRE IMP-03:
  IF FOR ALL record IN Request:
    Valid(record)
  THEN:
    Importer MUST attempt atomic commit of complete Request

REQUIRE IMP-04:
  WHEN commit attempt completes:
    IF commit succeeds
    THEN:
      Importer MUST return Success
    ELSE:
      Importer MUST return CommitError
      Importer MUST NOT change Destination

SCENARIO IMP-T01:
  GIVEN Destination = D0
  GIVEN Request = [validRecord, invalidRecord]
  WHEN Importer receives Request
  THEN result = ValidationError
  AND Destination = D0
```

The schema, destination change model, transaction scope, commit success predicate and error definitions must come from the owning domain contract. IMP-04 scopes both branches to a completed commit attempt. A complete contract must also define interruption, incomplete execution and how a commit outcome becomes authoritative. The scenario alone does not establish atomicity.

### 4.2 Proof grouping

```text
DEFINE EffectSet(d): complete normalized effects of Deduction d
DEFINE Group(d): Move containing Deduction d

REQUIRE GRP-01:
  FOR ALL distinct d1, d2 IN valid deductions:
    IF EffectSet(d1) = EffectSet(d2)
    THEN Group(d1) = Group(d2)
    ELSE Group(d1) != Group(d2)

INVARIANT GRP-02:
  FOR ALL d IN valid deductions:
    EXISTS EXACTLY ONE m IN returned Moves:
      m contains d

REQUIRE GRP-03:
  FOR ALL d IN valid deductions:
    Solver MUST retain complete proof evidence of d
```

Discriminator: deductions A and B have effects {1, 2}; C has effects {1, 3}. Expected groups: {A, B} and {C}. A shared effect does not imply equality.

The example assumes valid deductions come from a separately defined complete discovery operation. It does not establish canonical sorting, output closure against extra groups or full proof validation.

### 4.3 Concurrent operation

```text
INVARIANT LOCK-01:
  FOR ALL resource IN Resources:
    count(active owners of resource) <= 1

TRANSITION Acquire:
  State: Unowned -> Owned
  Preconditions: resource currently Unowned
  Effect: assign owner to requesting actor
  Atomic boundary: ownership check + owner assignment
```

This is a candidate state representation, not a concurrency proof. To define complete behavior, the authority must settle the race/failure branch, release semantics, owner identity and relevant liveness or fairness requirements. Where high risk warrants it, link a formal Alloy or TLA+/PlusCal model and define the relationship.

## 5. Human and agent use

**Human:** read the normative block and its definitions; use examples, diagrams and rationale to understand context. Prefer short named blocks that can be inspected independently.

**Implementation agent:** resolve the references and domain definitions, identify applicable obligations and negative behavior, inspect actual code, implement and verify without inventing missing decisions.

**Independent reviewer:** read the same source, derive expected behavior independently, assess actual implementation and discriminating evidence. An implementer's compact handoff is not the governing contract.

Compact agent reports can preserve precise references, statuses, evidence and blockers. Never remove a material qualifier or replace an unread normative source with a summary. No aggressive prompt rewriting is required by CSPE.

## 6. Research and validation programme

### Phase 1 — Corpus and semantics

Select a representative corpus: localized logic, complex mathematical or relational contracts, lifecycle transitions, compatibility and failure behavior, concurrency and architecture. Use public or synthetic examples for public release; private project examples remain private unless separately authorized.

Map material propositions in each source: actor, modality, predicate, condition, quantifier, temporal scope, effect and exception. Create competing plausible interpretations and independent expected meaning.

### Phase 2 — Grammar and vocabulary candidates

Create a small grammar kernel and an initial vocabulary from the corpus. Expand toward approximately 200 lemmas only where expressiveness or precision warrants. Freeze definitions for each experimental version. Test ambiguous binding, references, negation, cardinality, nested conditions, ordering, state changes and invalid syntax.

Measure tokenization with specified encodings rather than inferring from word or character counts. Compare readability before optimizing compression.

### Phase 3 — Deterministic parser

Define a minimal grammar and AST for the settled subset. Build a reference parser and corpus-based grammar conformance tests. Check that the parser rejects ambiguous or invalid references rather than guessing. Test canonical source-to-AST and round-trip equivalence where supported.

The parser establishes structural conformance, not domain correctness. Formal mappings need their own semantic specifications and verification.

### Phase 4 — Human and agent experiments

Compare at least:
A. Existing concise technical English.
B. Controlled prose with explicit terms, modality and complete requirements.
C. Structured CSPE with the same intended semantics.

Hold model, reasoning effort, baseline, source requirements, tools and review rubric fixed where practical. Use fresh contexts and comparable tasks. Verify semantic equivalence before running each arm. Do not expose prior solutions or implementation reasoning to independent reviewers.

Metrics:
- Human interpretation accuracy and time.
- Agent requirement extraction accuracy and errors by type.
- First-pass independent review acceptance and material findings.
- Correctness of implementation and discriminating permanent evidence.
- Input/output token totals including instructions, retrieval, retries and review.
- Time and realized cost per independently accepted task.

Treat 30–50% token reduction and reduced correction rounds as hypotheses. Report failures, uncertainty and limitations. Small pilots do not establish universal guarantees.

### Phase 5 — First public normative release

Promote rules only after the relevant meaning and examples are approved. Separate normative rules from research hypotheses. Publish versioned grammar, vocabulary, conformance corpus, transparent benchmarks and known limitations as appropriate. Do not require a parser or a particular AI provider for reading the standard.

## 7. Decisions to settle before normative v0.1

| Decision | Proposed default |
| --- | --- |
| Normative format | Restricted Markdown blocks, with ordinary prose for rationale |
| Grammar scope | Small parseable kernel rather than arbitrary English or general programming language |
| Vocabulary | Fixed core per version, extensible domain terms; target ~200 core lemmas |
| Passive and copula | Prohibit passive action requirements; express state/identity with predicates; allow explanatory prose |
| Article removal | Only if scope and referent remain explicit |
| Logical operators | Named, unambiguous operators; explicit grouping and bindings |
| Transition syntax | Reserve arrow for state transition; do not overload with inference or sequence |
| Formal verification | Use external formal models where justified; no unsupported claim of correctness |
| Public release | Original content under MIT after approval; no private examples |
| Adoption | New work and material revisions first; no bulk rewrite of accepted contracts |

## 8. References

- ASD-STE100: https://www.asd-ste100.org/
- EARS: https://research.manchester.ac.uk/en/publications/easy-approach-to-requirements-syntax-ears/
- ACE interpretation: https://attempto.ifi.uzh.ch/site/docs/ace/6.7/ace_interpretationrules.html
- SBVR: https://www.omg.org/spec/SBVR/
- Gherkin: https://cucumber.io/docs/gherkin/reference/
- NSM: https://onlinelibrary.wiley.com/doi/abs/10.1002/9781118611463.wbielsi150
- Basic English: https://snl.no/Basic_English
- Toki Pona: https://tokipona.net/
- E-Prime: https://www.generalsemantics.org/Applications-of-General-Semantics
- LLMLingua: https://aclanthology.org/2023.emnlp-main.825/
- TOON: https://github.com/toon-format/spec
- Alloy: https://alloytools.org/about
- TLA+/PlusCal: https://lamport.org/tla/high-level-view.html
- Structurizr DSL: https://docs.structurizr.com/dsl
- Information Mapping: https://informationmapping.com/pages/what-is-the-information-mapping-method
- BCP 14: https://www.rfc-editor.org/rfc/rfc2119 and https://www.rfc-editor.org/rfc/rfc8174

These references inform the proposed design. None establishes CSPE effectiveness or conformance.
