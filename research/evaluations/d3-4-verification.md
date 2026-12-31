# D3.4 structural conformance audit

**Status:** Same-author audit and reproducible evidence for [issue #17](https://github.com/ziggkaizen/cspe-specification/issues/17).
Recommendation for maintainer review, not independent review or a normative release.

## Pinned baseline

- Main: `421ef862a9e7103d3284af7ad4300e3748c0157b`.
- D2-C1: `b56a33a0e7ac271b09d357afacd98df7e43c85cc`, representation d3-ast-1.
- Parser: `7726cf3867ab9c78a2daecd055a4ad0e549828ca`.
- Validator: `839ce2ccb4576cccf16faadfa47b4be53c95ac41`.
- D3.1 fixture: `d6173ff5f947ceadb300f2d460fed23cc926f900`.

Candidate, parser, validator, fixtures and historical corpus are unchanged.
The source pins and exact expectations are enforced in
[the audit runner](../../conformance/d3-4/README.md).

## Historical corpus inventory

All 16 historical fenced CSPE bodies in seven pinned documents are
accounted for, including two kernel illustrations and 14 evaluation bodies
covering 13 distinct corpus cases (C10 appears twice). The K2 design document
contains no CSPE fence; its cases appear in the corresponding evaluation.
Untranslated source propositions are not represented as parsed examples.

| Document | Explicit D2-C1 selection accepted | Rejected |
| --- | --- | --- |
| kernel-k0 | EDIT_01 | — |
| kernel-k1 | LIFE_01 | — |
| kernel-k2 | None | None |
| D2.1 | C02, C03, C10, C11, C17 | — |
| D2.2 | C04, C06 | C01, C10 |
| D2.3 | — | C07, C08, C09 |
| D2.4 | C16 | C12 |
| Total bodies | 10 | 6 |

All 16 original historical selector pairs fail with VERSION /
UNSUPPORTED_CANDIDATE and no AST, including D2.4's earlier D2-C1 blob.
This is intentional version pinning, not automatic migration.

The six current-candidate rejections all first encounter an AND inside a
quantifier's formula delimiters where D2-C1 requires an explicitly grouped
connector formula. All are SYNTAX / UNEXPECTED_TOKEN:

| Manifest ID | First byte span (half-open) | Proposed added parenthesis pairs |
| --- | --- | ---: |
| C01_R1 | [667,670) | 4 |
| C10_R1-k1 | [731,734) | 1 |
| C07_R1 | [507,510) | 1 |
| C08_R1 | [2002,2005) | 9 |
| C09_R1 | [1234,1237) | 1 |
| C12_R1 | [467,470) | 1 |

The [manifest](../../conformance/d3-4/corpus.json) provides exact source
and proposal hashes, counted replacements and diagnostics, without changing
historical bytes. Each proposed group follows the existing connector
boundaries. All six proposals pass structural validation and actual emitted
AST checks; there are 17 added pairs in total. No token except parentheses
is changed. The proposals intentionally retain the historical scope and
glossary; structural acceptance cannot establish semantic equivalence.
Selection of a proposal as an approved evaluation stimulus requires review.

## Implementation and discriminator audit

Inspected the D2-C1 EBNF and lexical/layout rules, D3.1 representation,
parser logical-line normalization, lexer, line parser, block parser and
envelope/failure handling, plus the resolver's symbol construction,
ordered declaration processing, role/arity checks, lexical scopes, nominal
typing and validated envelope. The following maps the supported structural
surface to the unchanged prior discriminators and additional D3.4 tests.

| Boundary | Evidence and discriminator |
| --- | --- |
| Fragment, declaration, type-decl, field, type-list, type-name | D3.1 all-kinds exact AST contains entity, enum, record, sequence, predicate, value and action forms; D3.2 rejects missing/order/trailing syntax; D3.3 discriminates forward, unknown and wrong-role type reference. |
| Rule, body, clause, modality | All-kinds and wrapped-action ASTs cover FOR ALL clause, nested IF/ELSE, IF without ELSE, MUST formula, action subject and all three modalities. Prior malformed empty bodies/indentation/full consumption and nested ELSE tests. |
| Formula, atom, predicate-call, comparison | All-kinds exercises NOT, group, AND, OR, every quantifier, call and comparison; D3.4 rejects connector mixing and quantifier delimiter omission with exact spans. |
| Term, arg-list, literal | Prior exact AST/lex checks: name, signed integer, natural quantities, nested calls, one-or-more value/predicate arguments, zero-tail action. D3.4 checks decimal strings beyond 5000 digits and count without integer conversion. |
| Lexical tokens, layout, EOF | Physical/lexical rejects and exact spacing tests in D3.2, including malformed bytes, unsupported tokens, canonical numerals, wrap/indent and delimiter boundaries. D3.4 eight LF/CRLF, trailing-space and EOF variants with exact normalized projection, plus five malformed near-variants with exact phase/code/span. |
| Namespace and reserved identifiers | Prior duplicate/global/local namespace checks; D3.4 independently enumerates 23 reserved word tokens and 13 predefined names across nine name positions (324 rejects with exact spans), plus case-sensitive and separate-namespace acceptance. |
| Binding and scope | D3.3 nested/disjoint binder identities, leakage, shadowing and entity-only domains; D3.4 literal expected full reference map in a wrapped CRLF body. |
| Built-in and declared signatures | D3.3 built-ins, pre/post(Event), before(Event, Event), advance(Time, Seconds), INITIAL/FINAL, wrong role/arity/argument type, action actor and tail. All-kinds fixture includes exact type/reference maps. |
| Nominal equality and order | D3.3 record/sequence identity and unit mismatch; D3.4 12 nominal types x 12 x 6 comparisons, independent expected acceptance and types or exact diagnostic span: 40 valid, 792 WRONG_TYPE, 32 INVALID_ORDER. |
| AST and provenance | Prior exact full ASTs, schema and spans; D3.4 hand-authored entire cross-line CRLF tree, references and term types; 16 structurally accepted original/proposed corpus bodies checked for schema, maps, source hash and byte length. |
| Fail-closed outcomes | Prior exact selector/version, deterministic diagnostics, 500 fixed-seed malformed mutations, missing file, operational failures and actual CLI exits. D3.4 version wins over bad UTF-8, malformed physical bytes, depth/size guards and deterministic repeated malformed results. |

No confirmed parser/validator defect requiring a runtime change was found
during this bounded audit. The observed discrepancy is in historical
grouping under the revised grammar, not a reason to weaken the candidate.
The same-author oracle may share blind spots with the implementation.
This is not a proof that every possible input or combination is covered.

## Executed checks

Linux, Python 3.12.16, Node 24.24.0, development-only jsonschema 4.26.0.
From repository root:

```powershell
python -m unittest discover -s conformance/d3-4 -v
python -m unittest discover -s conformance/d3-3 -v
python -m unittest discover -s conformance/d3-2 -v
python -m compileall -q tools/reference_parser conformance/d3-4
python conformance/d3-1/check_seeds.py
node research/evaluations/k0-probe.mjs
node research/evaluations/k1-probe.mjs
node research/evaluations/k2-probe.mjs
node research/evaluations/d2-4-probe.mjs
```

| Check | Observed |
| --- | --- |
| D3.4 | PASS: 6 methods including 864 comparison and 324 reserved-name cases; inventory and proposed migrations, exact AST and diagnostic checks |
| D3.3 | PASS: 11 methods, exact 3 positive ASTs and 25 negative fixture expectations |
| D3.2 | PASS: 14 methods, including 500 fixed-seed mutations |
| D3.1 | PASS: 3 positive and 25 negative fixture records; 25 AST kinds |
| Compileall | PASS |
| K0, K1, K2, D2.4 probes | PASS: 44/44, 48/48, 44/44, 42/42 rows; 17/17, 19/19, 28/28, 15/15 deliberate alternatives distinguished |

The previous probes are finite same-author semantic/layout discriminator
experiments, not parser conformance or proofs. Local Linux checks only;
no native Windows execution, independent implementation, independent
review or comprehensive fuzz campaign.

## D3 exit recommendation

Recommend accepting the bounded structural tooling deliverables after
maintainer review of this audit and proceeding to D4 evaluation design.
No normative release. The six grouping proposals need review before use as
approved stimuli, and the inherited C05, C13, C14, C15, C18 and C19
remain unexercised in D2's corpus ledger. Preserve the distinction between
structural validity and external semantic review: no proof of truth,
authority, scope, clock basis, satisfiability, conflict freedom,
implementation behavior or semantic equivalence. D4 must use reviewed
semantics, independent interpretation/implementation scoring, held-out
cases and measured workflow cost; agent benefits and harness compatibility
remain untested.
