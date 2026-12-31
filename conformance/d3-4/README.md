# D3.4 bounded structural conformance audit

Non-normative evidence against D2-C1 blob
`b56a33a0e7ac271b09d357afacd98df7e43c85cc` and representation
`d3-ast-1`. See the [audit](../../research/evaluations/d3-4-verification.md).

Run from repository root with Python 3.12+ and the development-only
`jsonschema` package (also used by D3.1):

```powershell
python -m unittest discover -s conformance/d3-4 -v
```

- `corpus.json` inventories the seven historical kernel/evaluation documents,
  including K2's empty fence list, in document order. Every actual CSPE
  fenced body has an exact SHA-256, source Git blob, original selector and
  expected current-selector result. Body bytes include the final LF before the
  closing fence; no normalization or trimming.
- For six failures, the manifest separately records ordered, literal,
  count-checked replacements and a proposed result hash. Each replacement
  adds one explicit parenthesis pair. These are proposed syntax migrations,
  not an approved reinterpretation or automatic parser repair.
- `test_conformance.py` checks original selector rejection, explicit current
  selection, exact first rejection diagnostics, proposal bytes and structural
  output schema/maps; also exercises nominal comparisons, reserved names,
  a hand-authored full AST with physical spans, layout variations and
  fail-closed adversarial inputs.

The original source documents remain the historical record. The candidate
defines syntax and structural rules; the manifest and tests provide evidence,
not new language rules. None of these tests proves behavior, satisfiability,
semantic equivalence, external authority or human/agent performance.
