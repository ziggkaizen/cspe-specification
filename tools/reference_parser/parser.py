"""D2-C1 syntax-only parser. No name resolution or structural certification."""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import re
from typing import Any

CANDIDATE_ID = "D2-C1"
CANDIDATE_BLOB = "b56a33a0e7ac271b09d357afacd98df7e43c85cc"
REPRESENTATION = "d3-ast-1"
TOOL_VERSION = "d3.2"
MAX_SOURCE_BYTES = 1_048_576
MAX_NESTING = 100
KEYWORDS = frozenset(
    "TYPE ENTITY ENUM RECORD SEQUENCE PREDICATE VALUE ACTION RULE FOR ALL IN "
    "IF ELSE MUST NOT MAY AND OR EXISTS EXACTLY bytes seconds".split()
)
PREDEFINED = frozenset(
    "Integer Bytes Text Event Snapshot INITIAL FINAL pre post before Time Seconds advance".split()
)
DECLARATIONS = frozenset({"TYPE", "PREDICATE", "VALUE", "ACTION"})
COMPARISONS = frozenset({"=", "!=", "<", "<=", ">", ">="})
UNITS = frozenset({"bytes", "seconds"})
WORD = re.compile(r"[A-Za-z][A-Za-z0-9_]*")
NUMBER = re.compile(r"-?[0-9]+")
CANONICAL = re.compile(r"0|-?[1-9][0-9]*")
Node = dict[str, Any]


class ParseError(Exception):
    def __init__(self, phase: str, code: str, span: list[int] | None, message: str):
        super().__init__(message)
        self.diagnostic = dict(phase=phase, code=code, severity="error", span=span, message=message)


def fail(phase: str, code: str, span: list[int] | None, message: str):
    raise ParseError(phase, code, span, message)


@dataclass(frozen=True)
class LogicalLine:
    indent: int
    text: str
    offsets: tuple[int | None, ...]
    start: int
    end: int
    terminator: list[int]

    def span(self, a: int, b: int) -> list[int]:
        # Nonempty lexical tokens never include synthetic spaces. A gap can.
        physical = [offset for offset in self.offsets[a:b] if offset is not None]
        if physical:
            return [physical[0], physical[-1] + 1]
        pos = next((x for x in self.offsets[b:] if x is not None), self.end)
        return [pos, pos]


@dataclass(frozen=True)
class Token:
    text: str
    kind: str
    span: list[int]
    a: int
    b: int


def _physical_check(source: bytes) -> str:
    try:
        text = source.decode("utf-8", errors="strict")
    except UnicodeDecodeError as exc:
        fail("LEX", "INVALID_ENCODING", [exc.start, exc.end], "Expected valid UTF-8.")
    for i, char in enumerate(text):
        if char == "\r" and text[i:i + 2] != "\r\n":
            fail("LEX", "INVALID_CHARACTER", [i, i + 1], "Use LF or CRLF, not bare CR.")
        if char not in "\r\n" and not (" " <= char <= "~"):
            # All preceding characters have already been checked as ASCII.
            fail("LEX", "INVALID_CHARACTER", [i, i + len(char.encode("utf-8"))],
                 "Structural source permits ASCII printable characters and LF/CRLF only.")
    return text


def _layout(text: str) -> list[LogicalLine]:
    result: list[LogicalLine] = []
    depth = 0
    parts: list[str] = []
    offsets: list[int | None] = []
    indent = start = end = 0
    levels = [0]
    pos = 0
    physical = text.split("\n")
    if physical[-1] == "":
        physical.pop()  # A terminal LF does not introduce an additional blank line.
    for index, raw in enumerate(physical):
        line = raw.removesuffix("\r")
        content = line.lstrip(" ").rstrip(" ")
        spaces = len(line) - len(line.lstrip(" "))
        line_start = pos
        has_lf = index < len(physical) - 1 or text.endswith("\n")
        pos += len(raw) + int(has_lf)
        content_start = line_start + spaces
        if depth:
            if not content or spaces != indent + 2:
                fail("LAYOUT", "INVALID_CONTINUATION", [line_start, content_start],
                     "Continuation requires nonempty text exactly two spaces deeper than its first line.")
        elif not content:
            continue
        else:
            if spaces % 2 or spaces > levels[-1] + 2 or (not result and spaces):
                fail("LAYOUT", "INVALID_INDENT", [line_start, content_start],
                     "Indent exactly two spaces per block; top-level indentation is zero.")
            if spaces > levels[-1]:
                levels.append(spaces)
            else:
                while levels[-1] > spaces:
                    levels.pop()
                if levels[-1] != spaces:
                    fail("LAYOUT", "INVALID_INDENT", [line_start, content_start],
                         "Dedent to an open level.")
            if len(levels) > MAX_NESTING + 1:
                fail("INTERNAL", "RESOURCE_LIMIT", [line_start, content_start],
                     "Block nesting exceeds the implementation limit.")
            indent, start = spaces, content_start
        if parts:
            parts.append(" ")
            offsets.append(None)
        parts.append(content)
        offsets.extend(range(content_start, content_start + len(content)))
        end = content_start + len(content)
        for i, char in enumerate(content):
            if char == "(":
                depth += 1
            elif char == ")":
                depth -= 1
                if depth < 0:
                    fail("LAYOUT", "UNBALANCED_PARENTHESES",
                         [content_start + i, content_start + i + 1], "Unexpected closing parenthesis.")
            if depth > MAX_NESTING:
                fail("INTERNAL", "RESOURCE_LIMIT", [content_start + i, content_start + i + 1],
                     "Parenthesis nesting exceeds the implementation limit.")
        if depth:
            first_word = WORD.match(parts[0])
            if (indent == 0 or (first_word and first_word.group() in
                                DECLARATIONS | {"RULE", "FOR", "ELSE"})):
                fail("LAYOUT", "INVALID_CONTINUATION", [start, end],
                     "Declarations and RULE/FOR ALL/ELSE headers may not wrap.")
        else:
            result.append(LogicalLine(indent, "".join(parts), tuple(offsets), start, end,
                                      [line_start + len(line), pos]))
            parts, offsets = [], []
    if depth:
        fail("LAYOUT", "UNBALANCED_PARENTHESES", [len(text), len(text)],
             "Unfinished parenthesized clause at EOF.")
    return result


def _lex(line: LogicalLine) -> list[Token]:
    text = line.text
    tokens: list[Token] = []
    i = 0
    while i < len(text):
        if text[i] == " ":
            i += 1
            continue
        a = i
        match = WORD.match(text, i)
        if match:
            value = match.group()
            i = match.end()
            kind = "keyword" if value in KEYWORDS else "name"
        elif (match := NUMBER.match(text, i)):
            value = match.group()
            i = match.end()
            kind = "number"
            if not CANONICAL.fullmatch(value):
                fail("LEX", "INVALID_LITERAL", line.span(a, i), "Use canonical decimal integers.")
        elif text[i:i+2] in {"!=", "<=", ">="}:
            value, i, kind = text[i:i+2], i + 2, "punctuation"
        elif text[i] in "(),:=<>":
            value, i, kind = text[i], i + 1, "punctuation"
        elif text[i] in "+-.":
            fail("LEX", "INVALID_LITERAL", line.span(i, i+1), "Unsupported numeric spelling or punctuation.")
        else:
            fail("LEX", "INVALID_CHARACTER", line.span(i, i+1), "Unsupported structural character.")
        token = Token(value, kind, line.span(a, i), a, i)
        if tokens:
            prev = tokens[-1]
            gap = token.a - prev.b
            # Punctuation may touch words; contiguous word/number tokens cannot.
            if prev.kind != "punctuation" and kind != "punctuation" and gap == 0:
                fail("LEX", "INVALID_TOKEN_GAP", line.span(prev.a, i), "Separate adjacent tokens.")
            exact_pair = ((prev.text, value) == ("FOR", "ALL")
                          or (prev.text, value) == ("MUST", "NOT") and len(tokens) > 1
                          or prev.kind == "number" and value in UNITS)
            if exact_pair and gap != 1:
                fail("LEX", "INVALID_TOKEN_GAP", line.span(prev.a, i), "Expected exactly one ASCII space.")
            if prev.text == "EXACTLY" and kind == "number" and value.startswith("-"):
                fail("LEX", "INVALID_LITERAL", token.span, "EXACTLY requires a natural number.")
            if prev.kind == "number" and value in UNITS and prev.text.startswith("-"):
                fail("LEX", "INVALID_LITERAL", prev.span, "Quantity must be nonnegative.")
        tokens.append(token)
    return tokens


def _node(kind: str, span: list[int], **fields: Any) -> Node:
    return dict(kind=kind, span=span, **fields)


class _LineParser:
    def __init__(self, line: LogicalLine, tokens: list[Token], eof: int):
        self.line, self.tokens, self.i, self.eof = line, tokens, 0, eof
        self.nesting = 0

    def peek(self) -> str | None:
        return self.tokens[self.i].text if self.i < len(self.tokens) else None

    def error(self, message: str):
        if self.i < len(self.tokens):
            fail("SYNTAX", "UNEXPECTED_TOKEN", self.tokens[self.i].span, message)
        # Logical newline is not necessarily physical EOF.
        span = self.line.terminator
        fail("SYNTAX", "UNEXPECTED_EOF" if span == [self.eof, self.eof] else "UNEXPECTED_TOKEN",
             span, message)

    def take(self, text: str | None = None, kind: str | None = None) -> Token:
        if self.i == len(self.tokens):
            self.error(f"Expected {text or kind or 'token'}.")
        token = self.tokens[self.i]
        if (text is not None and token.text != text) or (kind is not None and token.kind != kind):
            self.error(f"Expected {text or kind}.")
        self.i += 1
        return token

    def span(self, start: int) -> list[int]:
        return [self.tokens[start].span[0], self.tokens[self.i-1].span[1]]

    def name(self, *, declaration: bool = False) -> Node:
        if declaration and self.peek() in PREDEFINED:
            self.error("A predefined name cannot be newly declared or bound.")
        token = self.take(kind="name")
        return _node("name", token.span, text=token.text)

    def complete(self):
        if self.peek() is not None:
            self.error("Expected end of logical line.")

    def list_of(self, read, *, empty=False) -> list[Node]:
        if empty and self.peek() == ")":
            return []
        items = [read()]
        while self.peek() == ",":
            self.take(",")
            items.append(read())
        return items

    def field(self):
        start = self.i
        name = self.name(declaration=True)
        self.take(":")
        type_name = self.name()
        return _node("field", self.span(start), name=name, type=type_name)

    def declaration(self) -> Node:
        start = self.i
        kind = self.take().text
        name = self.name(declaration=True)
        if kind == "TYPE":
            variant = self.take().text
            fields: dict[str, Any] = {"name": name}
            if variant == "ENUM":
                fields["members"] = self.list_of(lambda: self.name(declaration=True))
            elif variant == "RECORD":
                fields["fields"] = self.list_of(self.field)
            elif variant == "SEQUENCE":
                fields["element_type"] = self.name()
            elif variant != "ENTITY":
                self.i -= 1
                self.error("Expected ENTITY, ENUM, RECORD or SEQUENCE.")
            return _node(variant.lower(), self.span(start), **fields)
        self.take("(")
        parameters = self.list_of(self.name)
        self.take(")")
        fields = dict(name=name, parameters=parameters)
        if kind == "VALUE":
            self.take(":")
            fields["return_type"] = self.name()
        return _node(kind.lower(), self.span(start), **fields)

    def enter(self):
        self.nesting += 1
        if self.nesting > MAX_NESTING:
            span = self.tokens[self.i].span if self.i < len(self.tokens) else [self.line.end]*2
            fail("INTERNAL", "RESOURCE_LIMIT", span, "Recursive expression nesting exceeds limit.")

    def term(self) -> Node:
        self.enter()
        try:
            start = self.i
            if self.i < len(self.tokens) and self.tokens[self.i].kind == "number":
                number = self.take(kind="number")
                if self.peek() in UNITS:
                    unit = self.take().text
                    return _node("quantity", self.span(start), value=number.text, unit=unit)
                return _node("integer", number.span, value=number.text)
            name = self.name()
            if self.peek() != "(":
                return name
            self.take("(")
            args = self.list_of(self.term)
            self.take(")")
            return _node("value_call", self.span(start), callee=name, args=args)
        finally:
            self.nesting -= 1

    def formula(self) -> Node:
        self.enter()
        try:
            return self._formula()
        finally:
            self.nesting -= 1

    def _formula(self) -> Node:
        start = self.i
        token = self.peek()
        if token == "NOT":
            self.take("NOT")
            child = self.formula()
            return _node("not", self.span(start), formula=child)
        if token == "(":
            self.take("(")
            first = self.formula()
            if self.peek() in {"AND", "OR"}:
                connector = self.take().text
                formulas = [first, self.formula()]
                while self.peek() == connector:
                    self.take(connector)
                    formulas.append(self.formula())
                self.take(")")
                return _node(connector.lower(), self.span(start), formulas=formulas)
            self.take(")")
            return _node("group", self.span(start), formula=first)
        if token in {"FOR", "EXISTS", "EXACTLY"}:
            quantifier = self.take().text
            fields: dict[str, Any] = {}
            if quantifier == "FOR":
                self.take("ALL")
                quantifier = "FOR ALL"
            elif quantifier == "EXACTLY":
                count = self.take(kind="number")
                fields["count"] = _node("integer", count.span, value=count.text)
            fields["quantifier"] = quantifier
            fields["binder"] = self.name(declaration=True)
            self.take("IN")
            fields["domain"] = self.name()
            self.take("(")
            fields["formula"] = self.formula()
            self.take(")")
            return _node("quantifier", self.span(start), **fields)
        left = self.term()
        if self.peek() in COMPARISONS:
            operator = self.take().text
            right = self.term()
            return _node("comparison", self.span(start), left=left, operator=operator, right=right)
        if left["kind"] != "value_call":
            self.error("Expected comparison or predicate call.")
        return _node("predicate_call", left["span"], callee=left["callee"], args=left["args"])

    def clause(self) -> Node:
        start = self.i
        if self.peek() == "MUST":
            self.take("MUST")
            formula = self.formula()
            return _node("must", self.span(start), formula=formula)
        actor = self.term()
        modality = self.peek()
        if modality not in {"MUST", "MAY"}:
            self.error("Expected MUST, MUST NOT or MAY after actor.")
        self.take(modality)
        if modality == "MUST" and self.peek() == "NOT":
            self.take("NOT")
            modality = "MUST NOT"
        action = self.name()
        self.take("(")
        args = self.list_of(self.term, empty=True)
        self.take(")")
        return _node("action_clause", self.span(start), actor=actor, modality=modality,
                     action=action, args=args)


class _Parser:
    def __init__(self, lines: list[LogicalLine], tokens: list[list[Token]], eof: int):
        self.lines, self.tokens, self.eof, self.i = lines, tokens, eof, 0

    def peek(self) -> str | None:
        return self.tokens[self.i][0].text if self.i < len(self.lines) else None

    def error(self, message: str):
        if self.i == len(self.lines):
            fail("SYNTAX", "UNEXPECTED_EOF", [self.eof, self.eof], message)
        fail("SYNTAX", "UNEXPECTED_TOKEN", self.tokens[self.i][0].span, message)

    def line(self, indent: int) -> _LineParser:
        if self.i == len(self.lines):
            self.error("Expected logical line.")
        line = self.lines[self.i]
        if line.indent != indent:
            fail("LAYOUT", "INVALID_INDENT", [line.start-line.indent, line.start],
                 f"Expected indentation of {indent} spaces.")
        result = _LineParser(line, self.tokens[self.i], self.eof)
        self.i += 1
        return result

    def body(self, indent: int) -> list[Node]:
        if self.i == len(self.lines):
            self.error("Expected nonempty block.")
        if self.lines[self.i].indent < indent:
            self.error("Expected nonempty block.")
        items = []
        while self.i < len(self.lines) and self.lines[self.i].indent >= indent:
            p = self.line(indent)
            start = p.line.start
            if p.peek() == "FOR":
                p.take("FOR")
                p.take("ALL")
                binder = p.name(declaration=True)
                p.take("IN")
                domain = p.name()
                p.take(":")
                p.complete()
                body = self.body(indent + 2)
                items.append(_node("for_all_clause", [start, body[-1]["span"][1]],
                                   binder=binder, domain=domain, body=body))
            elif p.peek() == "IF":
                p.take("IF")
                condition = p.formula()
                p.take(":")
                p.complete()
                then_body = self.body(indent + 2)
                else_body = None
                if self.i < len(self.lines) and self.lines[self.i].indent == indent and self.peek() == "ELSE":
                    el = self.line(indent)
                    el.take("ELSE")
                    el.take(":")
                    el.complete()
                    else_body = self.body(indent + 2)
                items.append(_node("if", [start, (else_body or then_body)[-1]["span"][1]],
                                   condition=condition, then_body=then_body, else_body=else_body))
            else:
                item = p.clause()
                p.complete()
                items.append(item)
        return items

    def fragment(self) -> Node:
        declarations, rules = [], []
        while self.peek() in DECLARATIONS:
            p = self.line(0)
            declarations.append(p.declaration())
            p.complete()
        if not declarations:
            self.error("Expected at least one declaration.")
        while self.peek() == "RULE":
            p = self.line(0)
            p.take("RULE")
            name = p.name(declaration=True)
            p.take(":")
            p.complete()
            body = self.body(2)
            rules.append(_node("rule", [p.line.start, body[-1]["span"][1]], name=name, body=body))
        if not rules:
            self.error("Expected at least one RULE.")
        if self.i != len(self.lines):
            self.error("Expected RULE or EOF.")
        return _node("fragment", [0, self.eof], declarations=declarations, rules=rules)


def _envelope(candidate_id: str, candidate_blob: str, source: bytes | None) -> Node:
    return dict(candidate_id=candidate_id, candidate_blob=candidate_blob,
                representation=REPRESENTATION, tool_version=TOOL_VERSION,
                source_sha256=sha256(source).hexdigest() if source is not None else None,
                source_bytes=len(source) if source is not None else None,
                status="operational_failure", diagnostics=[], ast=None, tree=None,
                external_review="not_assessed")


def _record(result: Node, error: ParseError) -> Node:
    result["diagnostics"] = [error.diagnostic]
    result["status"] = ("operational_failure" if error.diagnostic["phase"] in {"IO", "INTERNAL"}
                        else "invalid")
    return result


def _version(candidate_id: str, candidate_blob: str):
    if (candidate_id, candidate_blob) != (CANDIDATE_ID, CANDIDATE_BLOB):
        fail("VERSION", "UNSUPPORTED_CANDIDATE", None, "Select the exact supported candidate ID and blob.")


def parse_bytes(source: bytes, candidate_id: str, candidate_blob: str) -> Node:
    """Parse immutable source bytes. Only status 'parsed' exposes a syntax tree."""
    if not isinstance(source, bytes):
        raise TypeError("source must be immutable bytes")
    result = _envelope(candidate_id, candidate_blob, source)
    try:
        _version(candidate_id, candidate_blob)
        if len(source) > MAX_SOURCE_BYTES:
            fail("INTERNAL", "RESOURCE_LIMIT", None, "Source exceeds the 1 MiB implementation limit.")
        text = _physical_check(source)
        lines = _layout(text)
        tokens = [_lex(line) for line in lines]
        tree = _Parser(lines, tokens, len(source)).fragment()
    except ParseError as exc:
        return _record(result, exc)
    except (RecursionError, MemoryError):
        return _record(result, ParseError("INTERNAL", "RESOURCE_LIMIT", None, "Parser resource limit reached."))
    except Exception:
        return _record(result, ParseError("INTERNAL", "INTERNAL_FAILURE", None, "Unexpected parser failure."))
    result["status"], result["tree"] = "parsed", tree
    return result


def parse_file(path: str | Path, candidate_id: str, candidate_blob: str) -> Node:
    """Bounded read wrapper; no write, mutation, implicit selection or Markdown extraction."""
    result = _envelope(candidate_id, candidate_blob, None)
    try:
        _version(candidate_id, candidate_blob)
        with open(path, "rb") as stream:
            source = stream.read(MAX_SOURCE_BYTES + 1)
        if len(source) > MAX_SOURCE_BYTES:
            fail("INTERNAL", "RESOURCE_LIMIT", None, "Source exceeds the 1 MiB implementation limit.")
    except ParseError as exc:
        return _record(result, exc)
    except (OSError, ValueError):
        return _record(result, ParseError("IO", "IO_FAILURE", None, "Source could not be fully read."))
    except (MemoryError, RecursionError):
        return _record(result, ParseError("INTERNAL", "RESOURCE_LIMIT", None, "Source acquisition resource limit."))
    except Exception:
        return _record(result, ParseError("INTERNAL", "INTERNAL_FAILURE", None, "Unexpected source acquisition failure."))
    return parse_bytes(source, candidate_id, candidate_blob)
