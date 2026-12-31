# Research programme

**Current activity:** Evaluation design (D4 on the [roadmap](../ROADMAP.md)); see the [proposed protocol](evaluations/d4-1-evaluation-protocol.md) and [evaluation source register](sources/d4-evaluation-source-register.md). The [draft public pilot kit](evaluations/d4-2/README.md) has undergone [independent review and preflight](evaluations/d4-3-admission-preflight.md); the [native host qualification](evaluations/d4-3b/README.md) begins with passive inventory; live execution remains gated and there are no measured D4 results yet.

Research findings inform language design; they do not establish normative rules. The [language design proposal](../design/language-design.md) records current hypotheses and proposed architecture.

## Research questions

- Which semantic primitives recur across software requirements and contracts?
- Which distinctions must remain explicit to prevent plausible misinterpretations?
- What is the smallest useful grammar and core vocabulary that preserves those distinctions?
- Which forms improve human interpretation and agent reliability?
- What happens to total workflow time, tokens and rework when semantics remain equivalent?

## Methods

1. Investigate primary sources for controlled language, structured requirements, formal methods and compact representations. Record citation, what the source establishes and relevant limitations.
2. Assemble an original or appropriately licensed corpus of representative contracts: functional requirements, mathematical/relational rules, data structures, state changes, failure handling, concurrency, architecture, compatibility and migration.
3. Assign stable case IDs. Record the source or origin, scope, licensing, intended meaning, material propositions, alternative interpretations and discriminating examples.
4. Derive candidate primitives and grammar structures from the corpus. Preserve technical vocabulary and explicit distinctions instead of imposing an arbitrary word quota.
5. Compare competing representations before proposing decisions. Record unexpressible constructs, ambiguity, regressions and unresolved questions.

## Evidence policy

Keep research notes, source claims, proposed interpretations and measured results distinct. Use public or synthetic examples for publication. Do not disclose private project content without separate authorization. A research source or benchmark does not validate CSPE by itself.

Create `sources/`, `corpus/`, and `evaluations/` as substantive artifacts become available. Do not duplicate the same information in separate normative and research documents.

## D1 completion

A reviewer can trace each proposed semantic primitive to representative cases or established sources; the corpus records material meanings and plausible incorrect interpretations; and open risks or gaps remain explicit. A frozen lexicon or parser is not required for discovery completion.
