# Controlled Software Primitive English (CSPE)

A proposed open language standard for software specifications shared by humans and AI agents.

CSPE aims to express complex software semantics through simple, composable, explicitly defined language primitives. It prioritizes semantic precision and human comprehension over brevity. Token efficiency, agent reliability and lower correction costs are research objectives, not established results.

## Status

**Experimental evaluation design.** D2-C1 consolidates the experimental K0–K2 language design into a proposed bounded candidate for structural tooling and planned evaluation. An experimental reference parser and structural validator with a CLI exist; no normative CSPE language version, grammar, core vocabulary or conformance suite has yet been released.

## Start here

- [Consolidated experimental candidate D2-C1](design/d2-candidate-c1.md) - current proposed grammar, interpretation and scope for experimental tooling and evaluation, not a release.
- [D3.1 reference representation](design/d3-1-reference-representation.md) - proposed AST, parser strategy and structural tooling contracts.
- [Experimental D3.3 structural validator](tools/reference_parser/README.md) - deterministic syntax and structural name/type validation APIs and CLI; bounded structural validation only.
- [D3.4 structural conformance audit](research/evaluations/d3-4-verification.md) - pinned corpus inventory, explicit grouping proposals, adversarial regressions and limits.
- [D4.3b native host qualification](research/evaluations/d4-3b/README.md) - passive host inventory; live execution remains blocked.
- [D4.3 admission preflight](research/evaluations/d4-3-admission-preflight.md) - independent reviews, corrected public pilot and proposed reduced resource envelope; live execution not authorized.
- [D4.2 pilot kit](research/evaluations/d4-2/README.md) - synthetic cases, three variants, isolated dry-run packs and checks; revised in D4.3a.
- [D4.1 evaluation protocol](research/evaluations/d4-1-evaluation-protocol.md) - proposed controlled human and agent evaluation, not measured results.
- [Consolidation and corpus coverage](research/evaluations/d2-4-consolidation.md) - case exercises, limitations and tooling handoff.
- [Language design proposal](design/language-design.md) - research synthesis and proposed architecture.
- [Research programme](research/README.md) - how the language will be investigated and evaluated.
- [Roadmap](ROADMAP.md) - planned deliverables and progression.
- [Contributing](CONTRIBUTING.md) - how to contribute evidence, examples and proposals.

## Project scope

- **Standard:** define common semantics, controlled vocabulary, and grammar.
- **Toolchain:** support deterministic parsing, validation and conformance testing when the language design is sufficiently established.
- **Agent integrations:** distribute shared skills and optional harness-specific plugins or extensions.

The standard is independent of any agent harness, model or proprietary platform. Tools and integrations must follow the standard, not define it.

## License

Original project material is available under the [MIT license](LICENSE). Referenced third-party work remains subject to its own terms. CSPE does not claim affiliation with or certification by the referenced standards or projects.
