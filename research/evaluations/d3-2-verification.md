# D3.2 reference parser delivery verification

**Status:** implementation and same-author verification for [issue #13](https://github.com/ziggkaizen/cspe-specification/issues/13), not independent review or a normative release.

## Authority and reconciliation

Base main: `a19c33f2cf41e48c7a75d34eae0f67d118b2d310` (merged D3.1).
The project owner approved D1–D3 in the project conversation. The governing
candidate now records the approved EOF, reserved-name and continuation
clarifications in its own §6; EBNF productions are unchanged.

- Supported D2-C1 blob: `b56a33a0e7ac271b09d357afacd98df7e43c85cc`.
- Superseded D2-C1 blob: `6fd493f2f7e53cfaee747dc0f51265ba64075e53`.
- Original D3.1 design blob: `1d7297664bd4a97386a4fab2e56db9016e931f59`;
  old decisions are retained as historical records with a forward link.
- D3.1 fixture blob: `d6173ff5f947ceadb300f2d460fed23cc926f900` (unchanged).
  The regression runner explicitly selects the new candidate for unchanged
  sources and expectations that were pinned to the superseded revision.
  Unsupported-selector fixtures retain their original requested selector.
  A dedicated test rejects the former D2-C1 blob even with the same ID.
  No automatic migration or compatibility claim is made by the parser.
- AST representation: unchanged `d3-ast-1`; syntax-only envelope extension
  documented in [API guide](../../tools/reference_parser/README.md).

The exact-source regression inputs have narrow LF checkout attributes so
Windows checkout settings do not change their Git blob pins. The parser still
accepts LF and CRLF bodies and records original byte positions.

## Acceptance criteria inspection

| Criterion | Actual implementation and check |
| --- | --- |
| Candidate revision and syntax-only API | `tools/reference_parser/parser.py`: explicit candidate selector, SHA-256 of bytes, distinct parsed status/tree; validated AST always null. Regression tests verify exact candidate and fixture blob pins, no stale selector acceptance and no certification of deferred name/type failures. |
| Lexical/layout/EOF/spans | Strict UTF-8 followed by ASCII checks; logical-line folding with original offsets; maximal words/numerals, operators, exact gaps, indentation/continuation; complete terminal line accepted without newline; malformed forms rejected. Exact AST and location assertions include CRLF, quantity wrap, standalone close, EOF and encoding. |
| All EBNF productions | Declaration variants, nonempty rules/bodies, clause types, same-level ELSE, modalities, formulas, quantifiers, comparisons, calls and exact literals. Prior all-kinds trees match, including all 25 kinds. Stated arities of syntax productions, not semantic function arities, are enforced. |
| Diagnostics and bounded failures | Deterministic single-error envelope, invalid versus operational failure, no partial success; byte-span checks and bounded file reads. Tested malformed bytes, wrong selection, path failure, resource limits and injected internal/recursion failures. |
| Regression seeds and additional cases | 3/3 exact prior trees, 14/14 prior syntax/version rejects; 11 NAME/TYPE negatives produce syntax-only trees and remain deferred. Focused tests include approved decisions, malformed inputs, wrapping continuity, full consumption, nested ELSE, precise spans, conflict scope, deterministic output, and 500 fixed-seed byte mutations. |
| Actual verification and limitations | Commands and observations below. Historical C12 mismatch is explicitly recorded and preserved rather than accepting an undocumented grammar variant. |

## Executed checks

Linux scratch environment, Python 3.12.16, Node 24.24.0, jsonschema 4.26.0
(development-only for the original D3.1 schema checker). No parser runtime
dependency. Native Windows execution not performed.

```powershell
python -m unittest discover -s conformance/d3-2 -v
python -m compileall -q tools/reference_parser conformance/d3-2
python conformance/d3-1/check_seeds.py
node research/evaluations/k0-probe.mjs
node research/evaluations/k1-probe.mjs
node research/evaluations/k2-probe.mjs
node research/evaluations/d2-4-probe.mjs
```

| Check | Observed |
| --- | --- |
| D3.2 unittest | PASS, 14 test methods including parameterized cases and 500 deterministic byte-mutation safety observations |
| D3.1 syntax projection | 3/3 complete tree matches (including byte spans) |
| D3.1 applicable negatives | 14/14 exact phase/code rejection (including version cases) |
| D3.1 deferred negatives | 11/11 parsed only; no validated AST; not counted as structural passes |
| Compileall | PASS |
| D3.1 schema/author-artifact checker | PASS, 3 positive and 25 negative seed records; 25 AST kinds |
| K0/K1/K2/D2.4 unchanged author probes | 178/178 expected rows; 79/79 deliberate alternatives distinguished |

The previous four probes were retrieved from the actual merged main and run
unchanged; they are semantic/layout author probes, not parser tests. The
500 fixed-seed mutations check that small arbitrary byte mutations return
parsed/invalid with well-bounded diagnostics rather than internal failure;
they do not assert which mutated bodies are grammatical or prove robust
handling of all input.

## Actual historical C12 discrepancy

The D2.4 consolidation document (blob
`7f616e8ad4ca55fbc26194418aca42e7e018b3d3`) contains two D2-C1 bodies.
An additional test explicitly selects the new candidate revision for both
unaltered bodies. C16 (SHA-256
`6b6fd3210f43ab06f970eee84619146716e7254b5b53e04b5f40267ac18cd057`)
parses. C12 (SHA-256
`a5cf078a26f9fff2548c7256b5edbaa3cdaedf3af55f669e6630860612ab997e`)
is rejected at bytes [467,470), the first AND in a quantifier body.
The quantifier's delimiter encloses a formula; the homogeneous AND group's
own parentheses are separately required by §5. The old body lacks that
pair. The previous finite probes did not parse this text.

The test preserves the original rejection and checks a separate **proposed
syntax correction**: add an explicit inner parenthesis pair around the
three-condition AND group of C12_R1's EXISTS body, resulting in the expected
NOT / EXISTS / AND syntax nodes. It does not rewrite the historical document,
change the grammar, certify domain intent, or establish semantic equivalence.
D3.4 should review and explicitly migrate the historical corpus, retaining
this discriminator.

## Remaining limitations and handoff

No name, type, role, shadowing, duplicate, reference, or semantic resolution
is performed (apart from statically reserved identifiers in new-name slots).
No general conformance, authority, implementation correctness of requirements,
behavior, performance, satisfiability, or language readability conclusion.
No CLI or distribution/skills integration. Full-source proof and independent
review are not claimed. D3.3 adds structural resolution; D3.4 audits the
broader corpus and adversarial cases. Maintainer review and human merge
remain required.
