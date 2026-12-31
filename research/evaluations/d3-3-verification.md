# D3.3 structural validator verification

**Status:** Implementation and same-author verification for [issue #15](https://github.com/ziggkaizen/cspe-specification/issues/15), not independent review or a normative release.

## Authority and unchanged predecessors

Base main: `689a1faf67b685cddf392ec4a8e39811c43b7629` (merged D3.2).
Governing D2-C1 blob: `b56a33a0e7ac271b09d357afacd98df7e43c85cc` (unchanged).
Representation: `d3-ast-1`. D3.1 fixture blob:
`d6173ff5f947ceadb300f2d460fed23cc926f900` (unchanged).
D3.2 parser implementation blob: `7726cf3867ab9c78a2daecd055a4ad0e549828ca`
(unchanged). The syntax-only API remains available; D3.3 adds the full
structural API and CLI without editing the language candidate or historical
examples. The test runner explicitly reselects the current candidate
for unchanged prior source and AST expectations, preserving unsupported
selectors. This is not parser-side automatic migration.

## Acceptance criterion inspection

| Issue #15 criterion | Actual artifacts and evidence |
| --- | --- |
| Deterministic API, exact AST and provenance | `tools/reference_parser/validator.py` composes the unchanged parser and separate resolver; no top-level parse tree or partial maps on validation failure; reports valid only with complete original tree and sorted reference/type maps. Exact prior full ASTs verified. |
| Name, role and binding resolution | Predefined symbols, declaration order without forward resolution, global uniqueness including enum members, distinct rule/local field namespaces, lexical lifetime and shadow checks. Tests distinguish unknown, premature, duplicate, wrong-role and inaccessible references. |
| Nominal structural typing | Entity domains and actors, action actor parameter and argument tails, predicate/value signatures, exact literal types, nominal comparisons, permitted ordering only. Structural success does not evaluate obligations or certify glossary/scope/clock basis. Tests distinguish identical-shape record/sequence types and cross-unit mismatches. |
| Diagnostics, operational outcome, CLI | Original byte spans, stable NAME/TYPE phase/code, source-order first check, exact version and inherited syntax/IO failure. CLI prints deterministic JSON and returns 0/1/2; missing file, bad selector, invalid body, resource/internal failure and output failure tested. |
| Prior fixtures and added discriminators | All 28 fixture classifications verified: 3 exact full ASTs and 25 expected rejection phase/code pairs (including 11 formerly deferred). 11 new test methods exercise multiple discriminating cases. D3.2 14 methods rerun unchanged. |
| Verification and limitations | Commands/results below; historical C12 rejection preserved, separate grouped proposal and C16 structurally validate. No release or behavior claim. |

The solver-free resolver only records symbolic references and nominal term types;
it does not calculate or evaluate a single expression. Rule IDs and record labels
are excluded from the reference map. Binder identities use structural JSON
pointers rather than line numbers or names alone; scope cleanup is explicit.
A call in each syntactic role must resolve to the corresponding role; type
names cannot be values. Action signature parameter zero is the actor, and
a separate action subject is checked against it. Exact integers and quantities
retain their original strings.

## Executed checks

Linux scratch environment, Python 3.12.16, Node 24.24.0, development-only
jsonschema 4.26.0 for the prior artifact checker and schema spot check.
No external runtime dependencies, no native Windows execution.

```powershell
python -m unittest discover -s conformance/d3-3 -v
python -m unittest discover -s conformance/d3-2 -v
python -m compileall -q tools/reference_parser conformance/d3-3
python conformance/d3-1/check_seeds.py
node research/evaluations/k0-probe.mjs
node research/evaluations/k1-probe.mjs
node research/evaluations/k2-probe.mjs
node research/evaluations/d2-4-probe.mjs
```

| Check | Observed |
| --- | --- |
| D3.3 unittest | PASS, 11 test methods with parameterized source cases and actual CLI subprocesses |
| Exact valid prior ASTs | 3/3 full trees, references and term_types match |
| Prior negative seeds | 25/25 phase/code matches (14 prior syntax/version, 11 name/type) |
| D3.2 regressions | PASS, 14 methods including 500 prior fixed-seed byte mutations |
| Compileall | PASS |
| D3.1 artifact/schema checker | PASS, 3 positive/25 negative seed records and 25 node kinds |
| Actual emitted AST JSON Schema check | 3/3 prior positive outputs accepted by unchanged schema; C16 and grouped C12 proposal also accepted |
| Unchanged K0/K1/K2/D2.4 author probes | 178/178 expected rows; 79/79 deliberate alternatives distinguished |

The four old probes were retrieved from merged main, Git blob identities
checked and executed unchanged. They remain semantic/layout author probes,
not structural conformance tests. The actual emitted AST schema check used
Draft202012Validator on each of the three validated fixture outputs and the
two structurally valid corpus outputs; the automated exact-tree/map
comparisons in the regression runner do not require jsonschema.

## Historical corpus and limits

The D2.4 document is preserved at blob
`7f616e8ad4ca55fbc26194418aca42e7e018b3d3`. C12's first AND still fails
at [467,470), as in D3.2. The separate proposed parenthesis-pair correction
and unaltered C16 structurally validate. No claim that the correction
establishes semantic equivalence or all historical examples are compatible;
D3.4 will audit and review explicit migrations.

Structural validation does not certify the external authority, glossary,
scope, clock basis, factual truth, satisfiability, conflicting obligations,
implementation or evidence. Local modal conflicts and false formulas can
be structurally valid. The D3.2 input/recursion limits remain; exhaustion
preventing result construction or process termination cannot guarantee
a diagnostic. Incorrect CLI usage and stdout failures may report only
on stderr. No full conformance claim, performance benchmark, normative
release, independent review or harness support claim. The D3.4 audit
and maintainer review/merge remain outstanding.
