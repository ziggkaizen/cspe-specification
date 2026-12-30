# D3.1 parser selection evidence

**Status:** Research and proposed implementation decision for issue #11, not a normative specification. Reviewed 2026-12-30 against [D2-C1](../../design/d2-candidate-c1.md), blob `6fd493f2f7e53cfaee747dc0f51265ba64075e53`. No third-party code copied or installed. This is a desk comparison, not a measured performance benchmark.

## Criteria

Exactly accept the bounded candidate; preserve original byte locations through strict folding; reject invalid layouts and token gaps; separate syntax from role/binding/type resolution; deterministic fail-closed diagnostics; minimal distribution and maintenance burden. Agent harnesses consume the same reference output, not separate grammars.

| Approach | Relevant capability from primary documentation | Fit and cost for D2-C1 |
| --- | --- | --- |
| Handwritten recursive descent, Python stdlib | [LLVM frontend tutorial, chapter 2](https://llvm.org/docs/tutorial/MyFirstLanguageFrontend/LangImpl02.html) illustrates recursive descent and a separate AST. | Small explicit dispatch, inspectable error boundaries and no generator/runtime dependency. Developer must maintain grammar fidelity and depth/EOF handling; no automatic conflict reporting. |
| Lark (Python) | [Parser algorithms](https://lark-parser.readthedocs.io/en/stable/parsers.html) describe LALR, Earley and explicit ambiguity handling. [Indentation example](https://lark-parser.readthedocs.io/en/stable/examples/indented_tree.html) uses a post-lexing stage. | Strongest alternative: grammar-driven checks and exploratory ambiguity analysis. Still needs candidate-specific physical folding, exact whitespace checks, original offsets, AST adapter and resolver. Default ambiguity selection is unacceptable for our unresolved semantics. Adds a runtime dependency. |
| ANTLR | [Project](https://www.antlr.org/) and [distribution](https://www.antlr.org/download) describe generated parsers and per-target runtimes. | Useful for larger shared grammars or multiple target languages; generator/runtime and generated artifacts add workflow overhead. Still need candidate-specific scanner, strict error policy, AST conversion and resolver. |
| Tree-sitter | [Introduction](https://tree-sitter.github.io/tree-sitter/) describes incremental concrete trees and robust handling of incomplete source. [External scanner](https://tree-sitter.github.io/tree-sitter/creating-parsers/4-external-scanners.html) explicitly supports custom indentation tokens. | Valuable later for editor highlighting and partial edits. Recovery-oriented CST does not by itself establish structural validity; generation, scanner and AST conversion are unnecessary for this first CLI. |

### Decision

Select Python 3.12+ standard-library recursive descent. D2-C1 has small keyword-led declarations/clauses, explicit connectors and delimited terms; the apparent shared-prefix choices can be factored without semantic backtracking (see [representation design](../../design/d3-1-reference-representation.md)). Custom layout is unavoidable even with a generator. Keep parsing pure from source bytes (no evaluation), and use a separate resolver. No need to introduce a dependency just to convert an already bounded grammar.

Consider Lark with explicit ambiguity checks if the direct implementation cannot implement candidate productions clearly, if grammar growth makes independent ambiguity detection valuable, or if D3.2 exposes a real ambiguity. Tree-sitter remains a possible non-authoritative editor adapter. Do not assume parser implementation or language equivalence until exercised. No throughput, token savings, maintainability or reliability claims are empirical here.
