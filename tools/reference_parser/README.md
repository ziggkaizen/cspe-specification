# Experimental CSPE reference parser and structural validator (D3.3)

The reference parser and structural validator are a standard-library Python 3.12+ library. It supports
exactly D2-C1 with the owner-approved D1–D3 clarifications in issue #13. The sole
language authority is [D2-C1](../../design/d2-candidate-c1.md), Git blob
`b56a33a0e7ac271b09d357afacd98df7e43c85cc`. The AST shape is the unchanged
`d3-ast-1` representation from [D3.1](../../design/d3-1-reference-representation.md).
The previous D2-C1 blob is not an accepted selector.

From the repository root, for example:

```python
from tools.reference_parser import CANDIDATE_ID, CANDIDATE_BLOB, parse_bytes

source = b"TYPE T ENTITY\nRULE R:\n  MUST 1 = 1\n"
result = parse_bytes(source, CANDIDATE_ID, CANDIDATE_BLOB)
assert result["status"] == "parsed"
assert result["ast"] is None
print(result["tree"])
```

Use `parse_file(path, candidate_id, candidate_blob)` for a bounded read of a single
body file. No package installation, runtime dependency, file writes, Markdown
extraction, automatic selection or repair.

## Result and scope

- The D3.1 envelope is extended for the syntax-only API with `tree` and status
  `parsed`. A parsed tree is distinct from a validated AST; `ast` is always null,
  including on success. No inferred references or term types are returned.
- `invalid` means unsupported selection or a lexical/layout/syntax error;
  `operational_failure` means acquisition, internal or bounded-resource failure.
  Both return one diagnostic and null tree and AST. Messages are not stable IDs.
- Version is checked before parsing or file access. The requested ID/blob are
  echoed. SHA-256 and length describe exact bytes, including both LF and CRLF.
  Acquired in-memory bytes have provenance even when invalid or too large.
  A failed or deliberately truncated file acquisition has null provenance.
- `representation` is `d3-ast-1`, `tool_version` is `d3.2`, and
  `external_review` is always `not_assessed`. The tree and envelope are
  JSON-compatible. Numeric values and counts are exact decimal strings.
- Physical byte spans are zero-based half-open; line terminator errors point to
  the actual newline (LF/CRLF), or zero-width EOF when no physical newline exists.
  Physical indentation is checked during layout folding and again when the
  parser expects a body or sibling. Literal and token-gap checks occur after
  folding. No inferred repair, skipped tokens, implicit precedence, or recovery.
- Reserved word tokens and predefined names in declaration/binder/label slots
  are rejected at SYNTAX as unexpected tokens; predefined references remain
  syntactically permitted. Duplicate names, shadowing of ordinary identifiers,
  undefined references, nominal type checks, arity and role checking are
  handled by the separate D3.3 validator (including its NAME/TYPE diagnostics).
- Maximum source size is 1 MiB; maximum open parenthesis depth, block nesting
  and nested expression parser frames are 100 each. These are implementation
  resource limits, not language restrictions. Mixed nested formulas/terms can
  reach the frame limit before the parenthesis limit. RecursionError and
  MemoryError within the parser are mapped to RESOURCE_LIMIT if a result can
  still be constructed. No promise of recovery from process termination or
  exhaustion that prevents constructing the error result. The pure API accepts
  immutable bytes; a non-bytes argument is a programmer error (TypeError).

The parser first checks encoding/physical characters, folds logical lines with
original byte mappings, lexes maximal tokens and exact gaps, then consumes all
logical lines in recursive descent. A logical-line cursor and exact indentation
checks implement NEWLINE/INDENT/DEDENT without requiring separate public tokens.
Only expression parentheses affect physical continuation; syntax confirms
the entire folded clause. No semantic execution or general equivalence
claim.

## Structural validation

```python
from tools.reference_parser import CANDIDATE_ID, CANDIDATE_BLOB, validate_bytes

result = validate_bytes(b"TYPE T ENTITY\nRULE R:\n  MUST 1=1\n",
                        CANDIDATE_ID, CANDIDATE_BLOB)
assert result["status"] == "valid"
print(result["ast"])
```

`validate_file(path, candidate_id, candidate_blob)` uses the same bounded body
acquisition as the syntax API. The validator returns the D3.1 envelope with
`tool_version: d3.3`. It has **no** top-level `tree` field: a complete
`ast = {tree, references, term_types}` is available only on `valid`.
The syntax tree is unchanged; maps use sorted JSON-pointer keys. No partial
tree or maps on invalid or operational failure. Check `status`, never merely
the presence of JSON.

Resolution processes declarations in source order with type dependencies
before insertion, then rules in source order with lexical binder lifetimes.
Global declarations and enum members share a namespace; rule IDs are separate,
record labels local, and binders cannot shadow global names or visible binders.
Earlier declaration names and binder names serve as references; predefined
symbols use builtin targets. No inferred subtype or coercion. All types
including record/sequence are nominal. Only the explicitly ordered numeric
types permit ordering; no cross-clock identity or basis is inferred.
No domain functions run. Neither contradictory local modalities nor false
requirements automatically imply structural invalidity.

First-error diagnostics follow the parser pipeline, then resolver traversal.
NAME covers duplicate/unknown/shadowed names and type-before-use; TYPE covers
wrong roles/arity/types, nonentity subjects/domains and illegal ordering.
A declaration duplicate is reported on its new label; type, role and binding
violations on the relevant name; arity on the callee; type mismatch on the
offending term; illegal ordering on the comparison. Resource and internal
failures are operational, not grammatical invalidity. The exact diagnostic
message is not a stable identifier.

### CLI

Run from the repository root:

```powershell
python -m tools.reference_parser body.cspe --candidate-id D2-C1 --candidate-blob b56a33a0e7ac271b09d357afacd98df7e43c85cc
```

Prints one deterministic JSON object to stdout. Exit 0 = structurally valid,
1 = invalid or unsupported candidate, 2 = operational failure or incorrect
CLI invocation. Invocation/output failures may only be reportable on stderr.
No success is implied by structural validity regarding source authority,
glossary, trace/clock scope, factual truth, satisfiability or implementation.
`external_review` remains `not_assessed`.

## Test

```powershell
python -m unittest discover -s conformance/d3-2 -v
python -m unittest discover -s conformance/d3-3 -v
```

See [D3.2 verification](../../research/evaluations/d3-2-verification.md) for
revision migration, scope and actual evidence. No normative language release.

See [D3.3 verification](../../research/evaluations/d3-3-verification.md) for structural validation evidence and outstanding D3.4 audit.
