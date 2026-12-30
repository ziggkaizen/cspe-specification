# CSPE experimental kernel K0

**Status:** Proposed, non-normative experiment; D2.1.  
**Kernel identifier:** K0 (Markdown fence `cspe-k0`). Pin this document's exact Git revision when using the experiment.  
**Basis:** [D1 findings](../research/d1-semantic-discovery.md), [reference corpus](../research/corpus/d1-reference-corpus.md), [design proposal](language-design.md).

K0 covers *static constraints and scoped decision obligations*. It is not a general specification language yet. The objective is to make reference, logic, modality, action roles and exact comparison explicit with little notation. Nothing here changes the governing corpus or constitutes CSPE v0.1.

## 1. The essential model

A K0 fragment describes one named contract scope, with an explicitly documented domain model and one complete interpretation of the relevant facts. It may describe static structure, a snapshot, or the facts and outcomes of a completed decision instance. It does not describe an execution procedure.

- **Domain:** a declared collection of possible entities in scope. A domain may be empty, finite or infinite. Quantification does not mean just the observed or tested entries.
- **Entity:** an identity-bearing member of a declared entity type. Two names, values or paths may refer to the same entity. Different variable bindings do not imply different identities.
- **Value:** typed data, including an exact scalar, record or ordered sequence. Equality is determined by the value type, not object identity or printed representation.
- **Predicate:** a declared true/false relation of typed arguments. A predicate describes a fact, not an instruction. A value function returns one typed value for each well-typed argument tuple.
- **Action:** a named occurrence with an explicit actor and ordered, typed arguments, evaluated within the stated decision scope. It does not imply implementation steps, timing, frequency, atomicity or an effect not specified by the contract.
- **Rule:** an obligation, prohibition or explicit permission applying to every binding for which its guards hold.
- **Scope:** case-local domain meanings, applicable decision/observation boundary and source authority. Every fragment must provide these in accompanying domain definitions; the K0 grammar does not yet encode scope metadata, version applicability or rule priority.

Only the fragment and its explicitly referenced domain definitions describe its candidate meaning. A borrowed or undefined technical word is not interpreted by model intuition. Unknown scope or missing semantics is a blocker. K0's fragments are experiments subordinate to the original corpus.

### What K0 does not assert

K0 constraints apply to a complete interpretation, not to partially observed runtime data. A determinate Boolean predicate must be true or false in that interpretation. If the application can distinguish unknown, use an explicit value such as an enum member `UNKNOWN`. Missing facts are not false by default; inability to establish a required premise does not establish conformance.

A rule guarded by a false condition imposes no consequence from that branch. Absence of a prohibition does not grant permission. Absence of an obligation does not prohibit an action. A fragment is not automatically a complete policy. K0 does not infer authority from test success, syntax validity, a newer file or a generated view.

## 2. Domain vocabulary and type declarations

Every fragment is self-contained in its declarations and case-local glossary. Identifiers have one declared role and exact case-sensitive spelling. A glossary supplies the actual referent, relation, value function meaning or action occurrence boundary; declarations supply the structure and argument types. Glossary text is not parsed in K0, and cannot introduce untraceable extra obligations; unresolved ambiguity remains an explicit limitation.

| Declaration | Meaning |
| --- | --- |
| `TYPE Account ENTITY` | Named domain of identity-bearing accounts in the stated scope. |
| `TYPE Status ENUM ACTIVE, INACTIVE` | Exactly the listed distinct value constants, no implicit member. |
| `TYPE Pair RECORD id: Text, outcome: Text` | Value type with exactly the declared named fields and their types. |
| `TYPE Output SEQUENCE Pair` | Ordered finite sequence of values of type Pair; repetition and empty sequence allowed. |
| `PREDICATE owns(Account, Resource)` | Boolean relation; argument roles in glossary, order significant. |
| `VALUE status(Account): Status` | Total typed value function independent of any action or mutation. |
| `ACTION delete(Account, Resource)` | Action signature: first argument is actor (entity), other arguments are affected entities or values in the stated order. |

Built-in value types:

- `Integer`: mathematical signed integer, no rounding or machine-overflow semantics assumed.
- `Bytes`: nonnegative integral byte count; exact unit. No implicit conversion to or from Integer.
- `Text`: exact sequence of Unicode scalar values, case-sensitive; no normalization or locale-dependent comparison. K0 supports typed Text values supplied by the domain, not a Text literal syntax.

Other types require a declaration. No subtype coercion, implicit cast, recursive type, overloaded signature or arbitrary untyped literal. Data types and their element/field types must be declared before use (built-ins predefined); type declarations cannot refer to themselves. Entity domains may be related through predicates or functions but do not implicitly overlap in type checking.

Value equality applies to same-type terms: entity equality compares identity in that domain; enum equality compares the declared member; Integer and Bytes compare exact numbers of the same type; Text compares its exact scalar sequence. Record equality compares all corresponding named field values using their types. Sequence equality compares equal length and same-type value equality of each position, preserving order and multiplicity. No structural identity across different declared nominal types. Ordering with `<`, `<=`, `>`, `>=` applies only to Integer and Bytes of the same type. No assignment operator.

For each entity domain, the glossary must say which entities belong, not merely supply a few example inhabitants. For each predicate/function/action, define every argument role, domain of applicability and the observation/result meaning. Predicates and functions are total for well-typed inputs; if application results can be unavailable, represent the unavailable alternative explicitly or leave the fragment unsupported. The glossary may define a predicate such as `active(account)` from an external status source; this does not grant authority to an implementation to choose the meaning.

## 3. Core forms

```cspe-k0
TYPE Account ENTITY
TYPE Resource ENTITY
PREDICATE active(Account)
PREDICATE owns(Account, Resource)
ACTION edit(Account, Resource)

RULE EDIT_01:
  FOR ALL account IN Account:
    FOR ALL resource IN Resource:
      IF (active(account) AND owns(account, resource)):
        account MAY edit(resource)
      ELSE:
        account MUST NOT edit(resource)
```

Example glossary: Account and Resource are the account/resource domains of a single edit-permission policy; active reports account status, owns relates each account to resources it owns, edit means an account performs an edit to the given resource within this policy scope. All predicate inputs are determinate in this experiment. The rule grants a local edit permission exactly for the positive branch; it does not require edits. It forbids edits for all other bindings. No external policy priority or timing is implied.

### Rules and scope

- `RULE id:` names a requirement group. A nonempty indented body contains clauses. Siblings conjoin their obligations; line order is not execution order.
- `FOR ALL x IN T:` applies its body for every member of declared entity type T. The variable is lexically bound within that body, including nested clauses. It is not a loop. An empty T imposes no obligations from the body.
- `IF formula:` applies its body when formula is true. Optional `ELSE:` at the same indentation immediately follows that body and applies when false. The condition must be determinate. No other rule is overridden by an ELSE.
- `MUST formula` requires formula to hold in every conforming interpretation for that binding. `MUST NOT formula` in this position is `MUST` followed by Boolean `NOT formula`; it requires the formula to be false.
- `actor MUST action(args)` requires the declared action occurrence in that decision scope.
- `actor MUST NOT action(args)` prohibits the occurrence.
- `actor MAY action(args)` explicitly authorizes the occurrence within this scope, without requiring it.

An action call has an explicit actor term before modality and only the remaining arguments in parentheses. Declarations include the actor as their first parameter. Actions never appear as Boolean predicates, function values, or logical expressions; a static fact about an observed action would need a separately defined predicate, not an implicit cast.

### Modal semantics on action tuples

For a fixed well-typed actor/action/argument tuple in one decision interpretation, evaluate all applicable clauses. Each MUST requires occurrence and grants local authorization; each MUST NOT forbids occurrence and denies local authorization; each MAY grants local authorization and allows either occurrence or non-occurrence.

| Applicable clauses on same tuple | Local conclusion |
| --- | --- |
| MUST | Required; occurrence must hold. |
| MUST NOT | Forbidden; occurrence must not hold. |
| MAY | Permitted, not required. |
| MUST and MAY | Required; compatible. |
| MUST NOT and MUST, or MUST NOT and MAY | Conflict. No silent priority; resolve with authority. |
| None | Unspecified by this fragment. Do not infer permission or prohibition. |

These are K0's own candidate local semantics, not a claim of BCP 14 or SBVR conformance. Authorization under this scope does not override any governing external gate. If scope or action identity does not match, the conclusions cannot be combined. Contradictory static obligations may likewise be unsatisfiable; K0 does not promise to detect all semantic contradictions.

An occurrence is Boolean (at least one occurrence fitting the glossary definition); K0 cannot constrain event count, order, duration, exactly-once execution or atomicity. A completed decision scope may define an action as producing the single final response; this is a domain meaning, not a general effect/count guarantee from action syntax.

### Logic and binding

Atoms are declared predicate calls or comparisons with same-type terms. A comparison is binary, not chained. `NOT` negates exactly one formula. Compound conjunctions/disjunctions always use parentheses and exactly one connector at that group level. AND means all operands true; OR is inclusive (at least one true). Mixed AND/OR requires explicit nested groups. No operator precedence inference or implicit grouping.

Examples: `(active(account) AND NOT suspended(account))`, `((p(x) OR q(x)) AND r(x))`, `NOT (p(x) AND q(x))`.

Formula quantifiers:

- `FOR ALL x IN T (formula)`: true iff every entity in T satisfies formula.
- `EXISTS x IN T (formula)`: true iff at least one entity in T satisfies formula.
- `EXACTLY n x IN T (formula)`: true iff the set of distinct entities in T satisfying formula has cardinality n, where n is a nonnegative integer literal. A count concerns entities, not repeated observations or relationship rows.

All binders scope over their explicit body (block or parenthesized formula); variables are lexical, no shadowing of visible bindings or declarations. A binder can range over an empty domain. Universal quantification over empty domain is true; existential is false; EXACTLY 0 is true, other exact counts false. In infinite domains, EXACTLY n is false if infinitely many satisfy. `EXACTLY` is not a count of action occurrences. No implicit existential introduced by a noun or article.

A guard states a sufficient condition for applicability of its consequence, not an "only if" relation. A necessary gate can be expressed with a prohibition under negation:

```text
IF NOT condition(request):
  owner(request) MUST NOT proceed(request)
```

This does not grant permission or require the action when the guard is false. The opposite reading is a material semantic error. To express both directions of a local permission policy, cover both branches explicitly, as EDIT_01 does. There is no built-in closed-world policy or priority ordering.

### Literals and terms

A term is a bound variable, a declared enum member, a numeric literal, a Bytes literal or a value-function call with typed arguments. Predicates and actions are not terms. Terms have no side effects. Integer syntax: `0`, `1`, `-1`, etc.; no leading zero, plus, decimal/exponent notation or thousands separators. Bytes syntax: nonnegative numeral followed by exactly one space and `bytes` (e.g. `1048576 bytes`). All other data are obtained through typed values, not silently parsed as strings, paths or identifiers.

## 4. Written grammar (candidate)

This is an EBNF-style description of the K0 syntax, not a parser or an implementation guarantee. Literal strings shown in quotes; square brackets denote optional items; braces denote zero or more repetitions; parentheses group grammar expressions. NEWLINE and INDENT/DEDENT refer to the line rules below.

```ebnf
fragment       = declaration, { declaration }, rule, { rule } ;
declaration    = type-decl | pred-decl | value-decl | action-decl ;
type-decl      = "TYPE", name, ( "ENTITY"
                  | "ENUM", name, { ",", name }
                  | "RECORD", field, { ",", field }
                  | "SEQUENCE", type-name ), NEWLINE ;
field          = name, ":", type-name ;
pred-decl      = "PREDICATE", name, "(", type-list, ")", NEWLINE ;
value-decl     = "VALUE", name, "(", type-list, ")", ":", type-name, NEWLINE ;
action-decl    = "ACTION", name, "(", type-list, ")", NEWLINE ;
type-list      = type-name, { ",", type-name } ;
type-name      = name ;

rule           = "RULE", name, ":", NEWLINE, INDENT, body, DEDENT ;
body           = clause, { clause } ;
clause         = "FOR ALL", name, "IN", type-name, ":", NEWLINE, INDENT, body, DEDENT
               | "IF", formula, ":", NEWLINE, INDENT, body, DEDENT,
                   [ "ELSE", ":", NEWLINE, INDENT, body, DEDENT ]
               | "MUST", formula, NEWLINE
               | term, modality, name, "(", [ arg-list ], ")", NEWLINE ;
modality       = "MUST NOT" | "MUST" | "MAY" ;

formula        = atom | "NOT", formula | "(", formula, ")"
               | "(", formula, "AND", formula, { "AND", formula }, ")"
               | "(", formula, "OR", formula, { "OR", formula }, ")"
               | "FOR ALL", name, "IN", type-name, "(", formula, ")"
               | "EXISTS", name, "IN", type-name, "(", formula, ")"
               | "EXACTLY", natural, name, "IN", type-name, "(", formula, ")" ;
atom           = predicate-call | term, comparison, term ;
predicate-call = name, "(", arg-list, ")" ;
comparison     = "=" | "!=" | "<" | "<=" | ">" | ">=" ;
term           = name | integer | natural, "bytes"
               | name, "(", arg-list, ")" ;
arg-list       = term, { ",", term } ;
```

Lexical and structural rules:

- Fenced Markdown block tag `cspe-k0`; one fragment per block, separate scopes. UTF-8 text; LF or CRLF accepted. Blank lines ignored. Declarations then rules; no duplicate rule IDs, declarations, enum members or record fields in their applicable namespaces. Rule IDs and type/symbol/enum/binder names use ASCII `[A-Za-z][A-Za-z0-9_]*`; names are case-sensitive. No implicit aliases.
- No reserved token or built-in type may be redeclared. All declared type names, predicate/value/action names and enum members are globally distinct within a fragment; rule IDs are separate. Record field names unique within the record (not callable symbols). No variable may shadow a visible binding or a declared symbol/type/enum member; a name may be reused in a disjoint scope.
- `natural` is `0` or an ASCII digit 1–9 followed by zero or more 0–9 digits. `integer` is natural or minus followed by nonzero natural. No `-0`. `bytes` is only a unit token; a Bytes literal must have one space before it.
- Indent exactly two ASCII spaces per nested block; no tabs, skipped levels, continuation lines or trailing unparsed text. Top-level declarations and rule headers have zero indentation. Ignore blank lines including their spaces, otherwise trim trailing ASCII spaces. Nonempty bodies required. Dedent to a previously open indentation level. ELSE attaches to preceding IF at same level in the same parent body; no orphan/duplicate ELSE.
- Tokens separated by ASCII spaces where needed; punctuation separates tokens; optional spaces adjacent to punctuation except within identifiers, multi-character operators, numeric literal and multiword keywords. Multiword keywords have one space between words. No comments inside blocks; rationale and examples outside. Longest matches for `!=`, `<=`, `>=`, and modality phrase MUST NOT only in the action modality position. After a clause-initial MUST, NOT begins the formula. A name followed by parentheses in an atom is a predicate call only if its declaration says predicate. A term call must be a declared value function; action call must be declared ACTION. Distinguish comparison of a value call from predicate call using signature and full form; undeclared or wrong-role calls are invalid. Integer followed by unit is a single typed Bytes term; `bytes` alone is invalid.
- Resolve bindings and validate arity, types, actor type, rule scope, enum membership and operator applicability. Rule clauses may combine static and action constraints, but action tuples cannot be used as formula atoms. Entity quantification only. All functions/predicates take at least one argument; action must have actor (may have zero remaining arguments). No zero-argument constants except declared enum members and literals.
- Matching structure without established domain meaning is insufficient for a usable contract. Invalid syntax/name/type is distinct from a syntactically possible but unsupported or unresolved requirement. No parser has validated this grammar yet.

## 5. Candidate vocabulary, not a dictionary quota

K0's structural vocabulary is the exact reserved token inventory: `TYPE ENTITY ENUM RECORD SEQUENCE PREDICATE VALUE ACTION RULE FOR ALL IN IF ELSE MUST NOT MAY AND OR EXISTS EXACTLY bytes` (22 distinct word tokens; multiword forms FOR ALL and MUST NOT use existing tokens). Built-ins `Integer Bytes Text` are reserved type names, not general English lemmas. Punctuation and operators are separate. Keywords have one structural role per syntactic context (NOT always logical negation in formula and prohibition within action modality).

The domain vocabulary is intentionally not globally frozen. Case-local defined terms demonstrate candidate reusable senses: `contains` (membership relation, not creation), `references` (association, not ownership), `active` (domain status, not permission), `role` (categorical value), `suspended` (domain status), `delete` (domain action), `reject` (refuse named request; no implied rollback), `process` (specified domain work), `return_diagnostic` (produce defined result), `start_export` (begin named operation). These are examples of terms to test for reuse; not approved cross-domain meanings or synonyms. No core verb dictionary is frozen. Token and lemma counts have different purposes; a small keyword set does not prove compactness.

Deliberate omissions: articles and copulas are not part of K0 structural syntax, but not forbidden in domain definitions or rationale. `SHOULD` needs a reviewed exception/deviation model; no SHOULD semantics yet. No arrows, assignment, implicit pronoun binding, exclusive OR, free-text condition, natural-language shorthand, arithmetic, generic null, missing-value logic, untyped equality, temporal constructs, state transitions, priority overrides, recursion, external references or derived-view generation. No formal mapping to ACE, Alloy, TLA+, or a particular programming language is claimed.

## 6. Boundary for next increment

K0 is not sufficient for C01's ordered effects, C04's version dispatch and publication semantics, C06–C09's state, atomicity, durable recovery and deadlines. It also cannot turn evidence or source authority into independently decidable rules. [The K0 evaluation](../research/evaluations/d2-1-k0-evaluation.md) identifies what is expressible, what is not and what to test next. Do not present these omissions as properties guaranteed by K0 or use the fragments as instructions for agents without the governing original requirements.
