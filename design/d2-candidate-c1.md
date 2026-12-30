# CSPE consolidated experimental candidate D2-C1

**Status:** Proposed bounded candidate for D3, not a normative release.  
**Identifier:** D2-C1. Exact revision is the Git blob of this document; D3.2 clarifications D1–D3 were approved by the project owner for issue #13. Previous blob: `6fd493f2f7e53cfaee747dc0f51265ba64075e53`. Fenced block: `cspe-d2-c1`.  
**Source baseline:** main at `959ac2a3f3b423b8ca8ec4d0d3022051ca7168b1`. K0 blob c3a272c1fe4c5a85eb06ba6b3b6a1db8a977898d; K1 blob c10cdbb2795943559a6e165cde7c14ff59ce188c; K2 blob 0a9e2fc6abb61fd84a0109e0e726df21b1bdeecd. [K0](kernel-k0.md), [K1](kernel-k1.md), [K2](kernel-k2.md) remain preserved experimental records, not additional governing text for this candidate.

This document consolidates the supported subset into one candidate. The only new language feature is explicitly bounded line wrapping. The definitions below resolve the D3 structural-validation target, without claiming full natural-language expressiveness or measured readability. If this candidate conflicts with source intent, report the conflict; do not reinterpret an approved requirement to fit syntax.

## 1. A contract has one authority

Use ordinary Markdown containing the following information, and one or more independently scoped candidate blocks:

- **Authority:** governing source/revision and status, requirement IDs, applicable approval/pin and external references where material. A generated explanation, example, test or passing result cannot change authority. Report unresolved conflicts before affected work.
- **Scope:** exact applicability, named domain members, boundaries, closure only over explicitly listed choices, observation completeness, decision/trace assumptions, clock basis if used. A complete observed prefix is not necessarily a completed operation.
- **Glossary:** precise definitions of declared entities, types, predicates, value functions, and actions, including all argument roles and actual observable occurrences. Distinguish observed facts from obligations. Specify exact source identity/value representation, not merely examples.
- **Rules:** the candidate block is the structured requirement source. Rationale, examples and evidence are marked explanatory, not additional independent normative obligations. Retain any requirement not safely expressible as explicitly scoped governing prose, referenced rather than duplicated. Do not label a partial translation complete.

The headings are a documentation convention, not grammar tokens or a machine-verifiable approval protocol. A structural validator consumes a single fenced body under its selected candidate version. It cannot validate natural-language glossary correctness, approval, reference version applicability or evidence completeness. An independent block does not import declarations from another. One approved source per obligation; alternative views may be generated with version provenance, not edited as competing contracts.

## 2. Model and vocabulary

A block constrains every complete interpretation within the declared scope, including nonconforming ones. A static scope describes structure, a snapshot or a completed decision. A trace scope describes one finite ordered observation; a timed trace optionally uses one named monotonic clock. The same syntax applies in all scopes. Trace built-ins may be used only with a declared trace scope; time types/terms require a declared single clock basis. External scope and basis are review obligations, not automatically inferred from syntax.

| Declaration | Meaning |
| --- | --- |
| `TYPE Account ENTITY` | Identity-bearing domain, possibly empty, finite or infinite. Not merely test members. |
| `TYPE Status ENUM ACTIVE, INACTIVE` | Exactly listed distinct values. |
| `TYPE Pair RECORD id: Text, outcome: Text` | Exact named fields and types; no implicit fields. |
| `TYPE Output SEQUENCE Pair` | Finite ordered values, duplicates and empty sequence allowed. |
| `PREDICATE owns(Account, Resource)` | Total Boolean relation; argument order significant. |
| `VALUE status(Account): Status` | Total typed, side-effect-free function. |
| `ACTION edit(Account, Resource)` | Declared occurrence; first argument is identity-bearing actor, remaining arguments explicit. |

Use exact case-sensitive, meaningful names; no unbound pronouns, undeclared shorthand, implicit entity or assumed word sense. Distinct bindings can refer to the same entity. Domain membership must be defined. Value/predicate functions are total for well-typed inputs, not automatically known from evidence. Explicit unknown outcomes use declared values (e.g. UNKNOWN enum); missing observation is not false. If required facts are unavailable and no declared alternative applies, report unresolved. No coercion, overloading, recursive type, implicit subtype, undeclared literal or hidden field access. Type definitions must precede their use.

### Predefined environment

| Name | Role and interpretation |
| --- | --- |
| Integer | Signed mathematical integer, no rounding/overflow. |
| Bytes | Nonnegative integral byte quantity. |
| Text | Exact Unicode scalar sequence; no normalization or locale comparison. Supplied by domain; no quoted literal syntax. |
| Event | Finite distinct event occurrence domain in current trace. |
| Snapshot | Finite distinct boundary identity domain in current trace. |
| INITIAL, FINAL | Snapshot constants, beginning/end of trace. |
| pre(Event), post(Event) | Total Snapshot functions immediately before/after occurrence. |
| before(Event, Event) | Strict earlier-event predicate in same trace. |
| Time | Exact rational coordinate in seconds in one named monotonic clock basis. |
| Seconds | Exact nonnegative rational duration in seconds. |
| advance(Time, Seconds) | Total exact addition of duration to coordinate, returns Time. |

The reserved word tokens are TYPE ENTITY ENUM RECORD SEQUENCE PREDICATE VALUE ACTION RULE FOR ALL IN IF ELSE MUST NOT MAY AND OR EXISTS EXACTLY bytes seconds (23 tokens). Multiword forms use those tokens. The predefined names in the table are reserved in this candidate. No numeric quota for domain verbs; each declared domain term has exactly its specified meaning. Punctuation separates tokens; do not infer a natural-language meaning for a symbol. Integer literals are signed canonical decimal; Bytes/Seconds literals are nonnegative integer followed by one ASCII space and bytes/seconds respectively. Other exact values, including fractional duration and Time coordinate, come from typed domain functions, not rounded literals.

Equality is same nominal type: entities compare stable identity, enum exact member, numeric exact value, Text exact scalar sequence, record all corresponding named fields recursively, sequence equal length and each position including multiplicity. No assignment. Ordering (<, <=, >, >=) is only between same-type Integer, Bytes, Time or Seconds; Time shares one established basis. No casts, cross-clock comparison, general arithmetic or general string literal. advance is the only predefined arithmetic operation.

## 3. Rules, logic and modalities

RULE names a nonempty requirement group. Sibling clauses conjoin obligations, not a procedure. FOR ALL x IN T applies the body to each declared entity member; binds x lexically. IF evaluates a determinate condition; ELSE applies only to the immediate same-level IF's false branch. A false guard without ELSE gives no consequence from that clause. A guard is not an only-if condition. Use explicit negative branch/prohibition where necessary.

A formula is a typed predicate call, binary comparison, NOT of one formula, explicit parenthesized group with only AND or only OR at that group level, or quantifier formula. AND means all true, OR inclusive. Mixed connectors require nested groups; no inferred precedence, chained comparison or implicit conjunction. FOR ALL x IN T (formula) is universal; EXISTS is at least one distinct entity; EXACTLY n counts distinct satisfying entities, not occurrences of an action or duplicated rows. Empty-domain universal true, existential false, exact zero true. Infinite domains meaningful; infinite satisfying members cannot equal a finite cardinality. Variables bind only within their explicit block/formula. No shadowing of declarations or visible bindings.

MUST formula requires truth; clause-initial MUST NOT formula is MUST of Boolean NOT. Actor/action clauses have a subject term before modality and action call with remaining typed arguments; declarations include actor first. Actions do not appear as formula atoms or terms. All applicable local clauses on the same actor/action/argument tuple and scope combine as follows:

| Applicable clauses | Conclusion |
| --- | --- |
| MUST | Required occurrence and local authorization. |
| MUST NOT | Forbidden occurrence and denied local authorization. |
| MAY | Explicit local authorization, not required occurrence. |
| MUST + MAY | Required, compatible. |
| MUST NOT + MUST or MAY | Conflict; no implied priority. |
| None | Unspecified, neither implied grant nor prohibition. |

Occurrence means at least one domain-defined occurrence within a completed decision scope; count/order/side effects require explicit additional assertions. In a trace, the glossary must identify actual occurrence evidence for any mapped action. A permission under a completed gate can apply to future work without requiring progress. No general permission from a false guard or lack of prohibition; no automatic authority from a local rule. Local structural completeness may explicitly name precisely which shape choices all rules constrain. Only for those choices does a satisfying well-typed shape qualify as admissible; no global closed world or application-wide admission. Contradictory requirements need resolution; structural validation does not promise to detect semantic unsatisfiability.

## 4. Trace and bounded time

A trace of n distinct events has n+1 distinct snapshots. pre(ei) is s(i-1); post(ei) is si. Adjacent events share the intermediate snapshot identity. Empty trace has one snapshot (INITIAL=FINAL). Equal observed values do not imply identical snapshot identities. before is irreflexive, asymmetric, transitive and total on distinct events in this one observation, not a clock, causal relation across threads, or duration. No cross-trace event/snapshot identities.

Quantify over all relevant events/boundaries, including incorrect ones. Require existence explicitly: a universal condition on an empty event domain does not imply an event occurred. Strict precedence needs an earlier matching occurrence, not mere coexistence. State invariants quantify every Snapshot; transitions compare domain-defined projections at pre/post of an Event. State equality requires an exact projection; snapshot identity comparison is not state equality. No-mutation requires forbidding actual relevant occurrence, including same-value mutation or undo where scoped; unchanged endpoint alone is weaker. No event ordering from source line order. Trace completeness is a domain observation duty, not something proven by passing a finite fixture.

Concurrent attempts need distinct identities, actual invocation/response boundaries, actual observable comparison/assignment and interfering effects. A claimed committing operation lies between its invocation and response and must satisfy actual pre/post constraints. A merged log or regrouped steps do not establish indivisible observation; require independently justified boundary and enough evidence for competing schedules. No general scheduler, partial order or linearizability proof.

Durable effects require independently established recoverable state and actual restored state projections. Preserve stable command, attempt, record/item and receipt identities and multiplicities; no acknowledgment alone proves commit. Separate actual mutation, enqueue, commit and recovery. A pre-ACK crash can already have committed. Exact restoration and retry requirements constrain observations with explicit failure assumptions; no implicit storage protocol, universal recovery success or exactly-once delivery. A failed terminal recovery where required is a violation, not an accepted scope exclusion. Incomplete recovery is not proof.

For an inclusive interval [E, advance(E, 30 seconds)], actual time t qualifies iff t>=E and t<=deadline. Require an occurrence when the scoped deadline matures under established full-interval conditions. Name the trusted clock, accuracy limits, actual event-time meaning and independently known horizon. Availability throughout differs from endpoint samples. Equal timestamps do not imply equal event identities/order. Complete interval coverage includes all relevant occurrences at the deadline timestamp. Unknown time cannot be fabricated as zero.

Deadline evidence (not grammar tokens): verified false continuity premise = not applicable; trustworthy horizon below deadline without established disqualifier = pending (early witness may be recorded); unknown essential evidence = inconclusive; mature, applicable, complete evidence with timely occurrence = satisfied observation; same scope without timely occurrence = violated. Missing evidence cannot be interpreted as false, zero or PASS. An independently established violation can still be reported from partial evidence. Other clauses may be assessed separately. Neither finite trace nor elapsed-time rule asserts unbounded progress, fairness, clock progress or termination.

## 5. Exact structural grammar

EBNF over logical lines after the layout rules in §6. Quoted literals are tokens; brackets optional, braces repetition, parentheses grammar grouping. NEWLINE/INDENT/DEDENT are logical line markers.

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
term           = name | integer | natural, ( "bytes" | "seconds" )
               | name, "(", arg-list, ")" ;
arg-list       = term, { ",", term } ;
```

## 6. Lexical rules and readable layout

UTF-8, LF/CRLF, ASCII spaces in structural source, case-sensitive ASCII names matching [A-Za-z][A-Za-z0-9_]*. No tabs, comments, string literals, bare prose, leading-zero numeral, -0, plus sign, decimal/exponent or thousand separators. natural = 0 or nonzero digit followed by digits; integer = natural or minus followed by nonzero natural. Longest operator match for != <= >=. Exact one ASCII space within FOR ALL, action modality MUST NOT and quantity literals; outside these, tokens separated where needed; optional spaces adjacent to punctuation. In clause-initial MUST, NOT is a formula token. A unit is not a standalone term.

Declarations precede rules; at least one declaration and one rule. Unique global declared type/predicate/function/action/enum names, no reserved-name collision, rule IDs unique in separate namespace, record fields unique within their record. Reserved word tokens and predefined names cannot be used as newly declared identifiers (including enum members), binders, rule IDs or record field labels. Other identifiers retain their specified namespaces. No visible binding shadowing (reuse in disjoint scopes allowed). Quantifiers bind entity types only. Value/predicate calls require one or more args with declared roles; each action requires a declared entity actor, zero or more remaining args. Built-in INITIAL/FINAL are the only predefined constant terms besides enum members and numeric literals. Call/atom distinction resolved by declared role and full form; no inferred coercion.

Top-level declarations/rules zero indentation; block indent exactly two ASCII spaces per level, dedent to open level. Blank lines outside wrapped expressions ignored; trailing ASCII spaces ignored. A complete final logical line may end at physical EOF without LF/CRLF; emit logical NEWLINE then required DEDENT markers and EOF without inventing source bytes. Incomplete constructs remain invalid. A declaration or RULE/FOR ALL/ELSE header remains on one physical line. New in D2-C1: allow wrapping a clause beginning with IF, MUST or an actor-action clause only while a parenthesis is open. A continuation:
- begins exactly two spaces deeper than the first physical line of that logical clause (not relative to previous line); all continuation lines use that same indent;
- contains nonempty text, no blank line, tab, or separate clause; count parentheses using literal characters (no quoted strings/comments exist); the open-parenthesis depth must stay nonnegative;
- joins to the previous content with one ASCII space after stripping its required indentation and trailing spaces; continue until depth returns to zero. The complete joined logical line must satisfy grammar and type rules. Parenthesis depth and the exact physical continuation rules determine folding, followed by parsing the entire logical clause. Do not infer a separate clause from a continuation keyword or indentation: a nested FOR ALL formula remains a formula. Reject extra clauses/actions that do not fit the folded production; report genuine ambiguity instead of using a heuristic. A colon ending IF appears after the condition closes. Closing parenthesis may be on the last continuation line at continuation indentation.
- never opens a body or binds a variable by indentation inside parentheses. A line with no open parentheses cannot continue. No splitting a contiguous token across physical lines. A wrap between words of a multiword form or between a numeral and its unit is legal only when the normalized form obeys the exact lexical rules (the join supplies one ASCII space). Reject unfinished parentheses, unexpected indentation, invalid header wraps or invalid logical lines, not guess intent.

Example (domain declarations/glossary omitted for illustration; same logical formula as an unwrapped IF):

```text
IF (active(account)
  AND role(account) = MODERATOR
  AND NOT suspended(account)):
  account MAY delete(comment)
ELSE:
  account MUST NOT delete(comment)
```

The continuation and body can share physical indentation because the parenthesis closure and colon end the logical header before body indentation is interpreted. Do not use visual wrapping as logical grouping; parentheses and connectors remain explicit.

## 7. D3 boundary and exclusions

D3 may parse declared supported grammar, resolve names/binders/types/arity, identify precise invalid locations and expose deterministic AST/diagnostics. No execution of glossary functions, evaluation of actual facts, general satisfiability proof, natural-language equivalence, domain policy/permission decision, time scheduling or automated rewriting of approved meaning. No implicit import/reference resolver or harness-specific rules. Unsupported syntax includes SHOULD, WHEN, arrows, assignment, implicit natural-language condition, arbitrary arithmetic, optional/null magic, priority override, recursive types, qualified enum names, implicit inheritance and general temporal/concurrency operators. Scope approval, evidence/provenance and structural completeness remain explicit prose conventions; unresolved authority blocks use even if syntax passes.

The [D2.4 evaluation and D3 handoff](../research/evaluations/d2-4-consolidation.md) records coverage, fixtures, deliberate omissions and decision gates. This candidate is not CSPE v0.1; use the exact version pin when testing and keep original requirement meaning authoritative.
