# D3.1 — Reference representation and parser implementation design

**Status:** Proposed implementation contract for D2-C1; not a language release.
**Authority:** [D2-C1](d2-candidate-c1.md), Git blob `6fd493f2f7e53cfaee747dc0f51265ba64075e53`, especially §§2–7; main baseline `4205611d1ef5f387b1cbf47b96648726a310f292`. [D2.4 evidence](../research/evaluations/d2-4-consolidation.md) is experimental evidence, not another grammar.
**Historical decision record:** D3.2 owner-approved grammar clarifications now reside in the current candidate; see [D3.2 syntax parser](../tools/reference_parser/README.md) for the exact supported revision and syntax-only API. The original D3.1 pins and fixture expectations below are retained as historical evidence.

**Representation revision:** `d3-ast-1`. Grammar remains in D2-C1; do not copy it into another authoritative document.

## Parser choice

See [parser research](../research/evaluations/d3-1-parser-selection.md). Select a standard-library Python 3.12+ reference implementation with an explicit physical-layout/token stage, small recursive-descent syntax parser and separate structural resolver. A direct library API is primary; a thin CLI can marshal the result. No third-party runtime dependency, generated parser, executable glossary, or harness dependency in D3. Revisit this choice if D3.2 finds genuine ambiguity, excessive complexity or unacceptable resource behavior.

Implementation sequence:

1. Accept immutable bytes and explicitly selected candidate identifier/revision. Decode strictly, retain bytes, validate physical characters and line endings. Fold only the permitted clauses with open parentheses, using §6. Keep a mapping from each real token to its physical byte interval; synthetic join spaces have no original byte. Produce logical NEWLINE/INDENT/DEDENT independently of parentheses and continuation indentation. Blank and trailing spaces have no semantic tokens.
2. Scan maximal names and numeric tokens, match longest comparison operator, preserve token gaps. Check the exact single-space requirements on the folded logical line, not by globally dropping whitespace. Classify keywords after maximal name scan. Reject invalid numeric spellings rather than splitting them into valid tokens.
3. Dispatch declarations by keyword, TYPE by variant, rules by RULE. Dispatch clauses by IF, FOR ALL, MUST or a subject term. Parse a term once in atom position: if a comparison follows, parse the right term; otherwise only a syntactic call can form a predicate atom. The resolver checks role. Parenthesized formula: parse first child, then either close (group) or collect a homogeneous connector list. Do not flatten nested groups. NOT and quantifiers recurse into their explicitly delimited operands. Follow the actual EBNF, including non-empty call argument lists except action tails. Consume exact logical line ending, block closure and EOF; no partial success. No speculative backtracking on whole subtrees or general precedence parsing.
4. Resolve predefined environment and declarations, checking declaration order of type references and global names. Type declarations cannot recursively reference themselves. Then walk rules using lexical scope stack; bind only entity domains and check visible-name shadowing. Resolve name references, nominal types, role, arity, equality/ordering, actor and argument types. An ELSE branch is not a continuation of binder scope inside the THEN branch. Disjoint binders may have the same spelling but not the same identity.
5. Serialize only after structural success. No runtime facts, execution, satisfiability, source-intent verification or approval checks. A locally contradictory set of obligations can be structurally valid.

## AST contract

[JSON Schema](../conformance/d3-1/ast.schema.json) defines JSON node shape, required properties and exact literal encodings. It is a representation schema, not a validator of CSPE source or type correctness. Objects have no semantic key order; arrays preserve source order, including fields, arguments, all connector children and sibling clauses. The root is a fragment. No inferred names, type coercion, implicit branches, implicit imports, sorting, simplification or normalization of nominal names. Every node carries `span`. All name occurrences, including binders and declared identifiers, are name nodes. A name node used as a term is the same shape as a name elsewhere; its parent slot determines role. A call in term position is `value_call`; a syntactically complete call in atom position is `predicate_call`, regardless of declared role until validation. In action position the actor is independent of the action arguments; the first declared parameter corresponds to the actor.

| D2-C1 productions | AST kinds |
| --- | --- |
| fragment, declaration variants | fragment; entity, enum, record, sequence, predicate, value, action |
| field, type-name, name | field; name |
| rule, body, clause | rule; arrays of clauses; for_all_clause, if, must, action_clause |
| modality | action_clause.modality = MUST / MUST NOT / MAY; static MUST NOT is must containing not |
| formula | predicate_call, comparison, not, group, and, or, quantifier |
| term, arg-list | name, integer, quantity, value_call; arrays of terms |
| natural / integer / units | integer.value; quantity.value and unit; quantifier.count (integer node, nonnegative) |

An explicit single-formula parenthesis pair is a group node. AND/OR group nodes include their enclosing parentheses. Quantifier delimiters belong to the quantifier, not an extra group. EXACTLY carries count; FOR ALL and EXISTS omit it. IF uses `else_body: null` if absent, nonempty array otherwise. No implicit logical meaning from line order. Literal values are canonical decimal strings, not JSON numeric values; integer and quantity distinguish units. Count uses an integer node constrained nonnegative. Text, rational Time and fractional Seconds are typed domain values, not additional source literal nodes; no AST materialization or floating point representation of domain values. The predefined exact interpretation remains D2-C1.

### Physical spans and identity

Span is a pair `[startByte, endByte]`, zero-based, half-open offsets into the original UTF-8 body (including CRLF and ignored bytes). Root spans entire input. Every other node spans from start of its first real token to end of its last real token, excluding external indentation, trailing spaces and final newline, including intervening original bytes. Composite clauses include their body and ELSE if present. A binder is the name occurrence after quantifier keywords. A modality is a string field; its diagnostic can target the physical tokens without a separate node. For an EXACTLY count, span covers digits only. Integer and quantity spans cover their full literal, even if physically wrapped. A multi-line span is a physical bounding interval, not reconstructed logical text. Keep token locations internally for precise diagnostics.

Physical line/column for display are derived from the original byte buffer: LF ends a line (CRLF counts as one line break), 1-based line and Unicode scalar column; EOF is a valid insertion position. Structural source is ASCII except invalid input; malformed UTF-8 uses byte positions, not invented scalar coordinates. Byte offsets are authoritative, not normalized text indices. AST equality includes spans; a formatting-independent projection removes spans recursively, not nodes, names, grouping, binding or types. Different layout need not produce equal source hashes.

### Parsed versus validated

Parsed is the syntax tree only; it has no claim of well-typedness. Validated representation is that identical tree plus two maps, with keys that are RFC 6901 JSON pointers from the root (empty string denotes root). No pointer incorporates a file path, line number, or tool-generated random ID. Array indices are zero-based decimal. Pointers are stable across physical wrapping of identical syntax, not across structural edits.

- `references`: every *use* of a type name, enum member, bound variable, predefined constant, predicate/value/action callee maps to a target. Target is either `{"decl": "/..."}` pointing at the declaring name node (including binder or enum member) or `{"builtin": "Event"}` (exact predefined name). Neither rule labels, declared identifiers nor field labels are uses. Numeric literals and quantifier counts have no reference. Unknown, wrong-role or inaccessible uses fail validation, not null targets.
- `term_types`: every term-position node, including actor, nested arguments, and comparison operands, maps to the exact nominal type name. Count nodes are not term positions. Quantity types follow units; bare integer is Integer. Predicate calls/formulas/action clauses have no term type. Type names are unique and already checked, so a string is sufficient. Type references in declarations, quantifiers and binder domains still occur in references.
- Validation does not mutate the tree or infer a runtime value; a map target is an identity, not a substituted value. All uses resolved exactly once; two disjoint bindings may share spelling but differ in pointer. Serialize maps with lexicographically sorted keys for deterministic CLI output. JSON object order itself carries no meaning.

## Version, provenance and outcome contract

Reference library input: (body bytes, candidate id, candidate blob revision). No auto-detection or legacy migration. Caller supplies the exact fenced body, not Markdown. Optional source label is diagnostic context only. Output envelope (proposed):
- `candidate_id`, `candidate_blob` echo requested selection; exact supported pair above.
- `representation`: d3-ast-1, `tool_version`: implementation version (not candidate version), `source_sha256`: lowercase hex SHA-256 of untouched bytes, `source_bytes`: exact length. Null hash/length only when source could not be fully acquired. Never hash a repaired or folded body instead.
- `status`: valid / invalid / operational_failure; `diagnostics`: ordered array; `ast`: validated tree and maps only for valid, otherwise null. A separate debugging parse API may expose syntactic AST but not a successful validation outcome.
- `external_review`: not_assessed for authority, glossary, scope/clock basis, observation completeness, behavior and satisfiability; never infer PASS from structure.
- CLI exits 0, 1, 2 for valid, invalid (including unsupported version), operational_failure respectively. JSON on stdout if possible; operational failure writing the result itself may only be reportable on stderr. No success on unreadable input, trapped internal error or resource limit.

Diagnostics: stable code, severity error, phase, span (null only if no physical position applies), human-readable actionable message; optional related spans for conflicting declarations. EOF error zero-width at EOF. Report first failure in pipeline order: VERSION, IO acquisition (if version supported), initial decoding/physical-character LEX checks, LAYOUT, token/gap LEX checks, SYNTAX, NAME/TYPE resolution in deterministic traversal order. A token-gap check requires the folded logical line; do not promise it precedes a blocking layout fault. For resolution, report the first failed check in source traversal with declaration and lexical scope constraints, not guessed fixes. D3.2–D3.3 may refine ordering for inputs with several failures; seeds isolate primary fault. Fail closed with one error sufficient; no recovery-generated successful AST. Message wording is not a compatibility contract.

| Phase | Stable initial code(s) | Meaning |
| --- | --- | --- |
| VERSION | UNSUPPORTED_CANDIDATE | Unsupported ID or revision; no fallback. |
| LEX | INVALID_ENCODING, INVALID_CHARACTER, INVALID_LITERAL, INVALID_TOKEN_GAP | Reject lexical violations. Exact spacing checks after folding still use lexical diagnosis. |
| LAYOUT | INVALID_INDENT, INVALID_CONTINUATION, UNBALANCED_PARENTHESES | Invalid block or physical continuation; no layout inference. |
| SYNTAX | UNEXPECTED_TOKEN, UNEXPECTED_EOF | Unsupported construct, malformed or incomplete production. |
| NAME | DUPLICATE_NAME, RESERVED_NAME, UNKNOWN_NAME, SHADOWED_NAME, TYPE_BEFORE_USE | Resolution failure. |
| TYPE | WRONG_ROLE, WRONG_ARITY, WRONG_TYPE, NONENTITY_BINDER, NONENTITY_ACTOR, INVALID_ORDER | Nominal validation failure. |
| IO | IO_FAILURE | Source unavailable or incomplete acquisition. |
| INTERNAL | INTERNAL_FAILURE, RESOURCE_LIMIT | Operational failure; no language-invalid claim when implementation cannot complete. |

Version error has null span. Unsupported syntax within supported version is a syntax/lex error rather than version failure. Diagnostics for malformed encoding span invalid bytes; diagnostics for misplaced indentation highlight indentation or insertion point. Resource limits (including recursion, input size or numeric conversion) must not silently change semantics or masquerade as invalid grammar. D3.2 must document supported resource behavior and test clean failure. Decimal strings avoid host integer digit/size constraints for syntax.

## Grammar questions before claiming conformance

The shared prefixes of predicate and value calls do not require ambiguity resolution by guessing: full syntactic form followed by declared role is specified in D2-C1. Static MUST NOT vs subject MUST NOT, FOR ALL clause vs quantified formula, and wrapped IF body vs continuation are likewise resolved by position and the explicit delimiters. Do not use parser-generator priorities to hide alternatives.

Open edge cases to escalate to the candidate authority before making general acceptance claims:
- D2-C1 EBNF requires logical NEWLINE on the final clause but does not explicitly state whether EOF without a physical LF/CRLF synthesizes it. Seeds use a terminal newline. Test both forms in D3.2 after decision.
- §6 says rule IDs use a separate namespace and global reserved-name restrictions apply; whether a rule ID or record field may reuse a predefined/reserved *name* is not stated as clearly as for global declarations. Reserved word tokens cannot be name tokens. Do not infer a broader or narrower predefined-name collision policy; obtain explicit decision for those label edge cases.
- A physical continuation must contain no separate clause and the folded expression must parse. If a potential boundary can be read differently under those tests, report the ambiguity rather than silently accepting another interpretation.
- Diagnostics for malformed input with multiple competing violations and operational resource limits are implementation policy, not new language constructs. No exact cross-implementation ordering claim for those until tested.

These are bounded questions for D3.2, not a reason to invent semantics or amend D2-C1 in a tooling PR. Affected cases must not be reported valid before resolution. No normative CSPE release, no parser, no conformance or human/agent reliability claim is made here.

## Fixture handoff

[Fixture seeds](../conformance/d3-1/README.md) provide exact source bytes via JSON string, expected syntax trees and validation maps for positive cases, diagnostic-class expectations for negatives and version failures. They are author-designed expectations, not parser output. D3.2 implements syntax and D3.3 structural resolution against the candidate; D3.4 expands and audits the corpus, prior examples and adversarial cases. Passing representation checks only confirms consistency of the authored artifacts, not the language parser.
