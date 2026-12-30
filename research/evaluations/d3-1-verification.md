# D3.1 delivery verification

**Status:** Same-author verification of proposed representation and seeds, not independent review or parser conformance. Issue [#11](https://github.com/ziggkaizen/cspe-specification/issues/11); parent main `4205611d1ef5f387b1cbf47b96648726a310f292`; candidate blob `6fd493f2f7e53cfaee747dc0f51265ba64075e53` confirmed on main.

| Issue acceptance criterion | Artifact / evidence |
| --- | --- |
| Compare parser approaches | [Selection evidence](d3-1-parser-selection.md), four alternatives, primary documentation and explicit dependency/maintenance rationale. |
| Deterministic AST | [Representation contract](../../design/d3-1-reference-representation.md), [schema](../../conformance/d3-1/ast.schema.json), all 25 node kinds exercised; exact number strings, pointer-scoped binders, physical byte spans and distinct parsed/validated representations. |
| Version/source and diagnostics | Representation contract: supported pair, byte hash, independent representation/tool version, fail-closed output, stable diagnostic codes, exit status and external-review exclusion. |
| Positive/negative seeds and ambiguity disclosure | [28 source seeds](../../conformance/d3-1/fixtures.json): 3 expected valid, 25 expected invalid. Two physical forms have identical span-free validated AST and distinct byte hashes. Third valid case contains an intentionally conflicting pair of action clauses, absent ELSE, wrapped actor call and split quantity. Unresolved EOF, predefined label naming and potential continuation-boundary questions recorded in design; no silent grammar change. |
| Verify artifacts and limitations | Commands and observed results below; no parser is implemented or tested in this delivery. |

## Executed checks

Local Linux scratch execution, Python 3.12.16, jsonschema 4.26.0, Node 24.24.0. The actual merged probe sources were retrieved from GitHub and run unchanged. The new fixture checker was run on the proposed files before uploading.

```powershell
python conformance/d3-1/check_seeds.py
node research/evaluations/k0-probe.mjs
node research/evaluations/k1-probe.mjs
node research/evaluations/k2-probe.mjs
node research/evaluations/d2-4-probe.mjs
```

| Check | Observed |
| --- | --- |
| JSON Schema meta-validation, expected positive AST shape, source span bounds and named token slices, reference target identity/visibility and completeness, term map coverage, wrap projection | PASS; 3 positive and 25 negative seed records, 25 distinct AST kinds |
| all-kinds / all-kinds-wrapped-crlf | 55 reference uses and 38 term types each |
| wrapped-action-quantity-conflict | 7 reference uses and 8 term types |
| K0 author probe | 44/44 expected rows; 17/17 deliberate alternatives distinguished |
| K1 author probe | 48/48; 19/19 |
| K2 author probe | 44/44; 28/28 |
| D2.4 author probe | 42/42; 15/15 |
| Total predecessor evidence | 178/178; 79/79 |

Expected positive-source SHA-256 (untouched source bytes, computed by checker):
- all-kinds: `08866469407bf3e8b552b09db96a82a0128d4e9141c102106a4d4cc029b4f2ba`
- all-kinds-wrapped-crlf: `d06988dff7ddc23622b5332244c251b5407ea67fd896be1ec6bbc9af0d9acb5e`
- wrapped-action-quantity-conflict: `9e2e56c19e6cf6b7b890b286fc99078d8786fc401cc26a59194b7548c8104ebf`

## Limits and remaining gate

The checker validates authored representation shape and selected internal consistency properties; it does not parse source, fully infer or verify nominal typing, check negative rejection by a parser, or certify diagnostic locations. The 25 negatives are expectations, not passed parser tests. Same-author artifacts can share mistakes. D3.2–D3.4 must implement and audit the parser/resolver, pin decisions on unresolved cases, expand seeds and test failure behavior and actual converted corpus fragments. No measured performance, semantic equivalence, language release or agent harness support. Maintainer review and merge remain separate.
