# CSPE roadmap

This is a development direction, not a commitment to dates or untested design choices. GitHub issues and milestones track the actual work. Review and approval determine when a language proposal becomes normative.

## D1 — Semantic discovery

**Goal:** identify the smallest useful set of semantic and grammatical building blocks for general software specifications.

- Research relevant controlled natural languages, requirements notations, formal methods, and token-efficiency evidence.
- Create a representative, rights-cleared reference corpus.
- Identify atomic propositions, quantifiers, modality, references, temporal scope, relationships, and failure cases.
- Compare alternative formulations and plausible incorrect interpretations.

**Exit:** traceable discovery findings and a corpus that supports a first language-design test.

## D2 — Experimental language kernel

**Goal:** define and test an initial controlled vocabulary, grammar and interpretation rules.

- Establish defined core concepts and extensible domain vocabulary.
- Resolve scope, binding, logical operators and normative modality.
- Test expressiveness and human readability on the corpus.
- Document limitations and unresolved cases; avoid arbitrary vocabulary quotas.

**Exit:** reviewed candidate semantics and grammar for a bounded subset.

## D3 — Reference tooling and conformance

**Goal:** develop deterministic reference tooling only for settled language constructs.

- Define grammar and abstract syntax representation.
- Build a parser and validation checks for the supported subset.
- Establish implementation-independent positive and negative conformance fixtures.
- Verify that unsupported or ambiguous constructs fail explicitly.

**Exit:** reproducible structural validation evidence; no unsupported claim of full semantic verification.

## D4 — Human and agent evaluation

**Goal:** evaluate CSPE against concise conventional specifications and controlled prose without changing intended semantics.

- Compare interpretation accuracy, implementation correctness, review findings and rework.
- Measure full workflow token use, time and cost where observable.
- Publish methods, evidence limitations, failures, and negative findings.

**Exit:** reviewed evidence sufficient to decide what is ready for the first release.

## R1 — First normative specification release

Publish the approved language subset and its conformance requirements, examples, version identifier, known limitations and available reference tooling. Tag the exact released source. Do not require any particular harness or model to read CSPE.

## I1 — Agent integration and distribution

Agent integration is part of project scope. Develop it against reviewed language rules.

- Author a portable shared Agent Skill.
- Package harness-specific adapters, plugins or extensions only where they add value.
- Prioritize Codex, Claude Code, Antigravity and Gemini CLI; evaluate Cursor, GitHub Copilot, OpenCode and other harnesses.
- Version-pin rule resources and verify installation, discovery, invocation and behavior per supported platform.
- Add optional deterministic validators, commands, rules and hooks only where justified.

Harness capabilities differ. Do not claim compatibility until tested. Skills, tools and integrations must use the same language specification and must not alter user intent or silently rewrite approved source material.

## Repository growth

Create `spec/`, `examples/`, `conformance/`, `tools/`, `skills/`, and `integrations/` when their first substantive deliverables are ready. Add release history at the first release. Do not create placeholder directories or a parallel specification.
