"""Structural resolution for D2-C1; never evaluate domain values or obligations."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .parser import Node, ParseError, parse_bytes, parse_file, fail, _record

TOOL_VERSION = "d3.3"
ORDERED = frozenset({"Integer", "Bytes", "Time", "Seconds"})


@dataclass(frozen=True)
class _Symbol:
    role: str
    target: tuple[str, str]
    type_name: str | None = None
    entity: bool = False
    parameters: tuple[str, ...] = ()

    def reference(self) -> dict[str, str]:
        key, value = self.target
        return {key: value}


def _builtins() -> dict[str, _Symbol]:
    types = ("Integer", "Bytes", "Text", "Event", "Snapshot", "Time", "Seconds")
    symbols = {n: _Symbol("type", ("builtin", n), entity=n in {"Event", "Snapshot"})
               for n in types}
    for n in ("INITIAL", "FINAL"):
        symbols[n] = _Symbol("constant", ("builtin", n), "Snapshot")
    for n in ("pre", "post"):
        symbols[n] = _Symbol("value", ("builtin", n), "Snapshot", parameters=("Event",))
    symbols["before"] = _Symbol("predicate", ("builtin", "before"), parameters=("Event", "Event"))
    symbols["advance"] = _Symbol("value", ("builtin", "advance"), "Time",
                                 parameters=("Time", "Seconds"))
    return symbols


def _error(phase: str, code: str, node: Node, message: str):
    fail(phase, code, node["span"], message)


class _Resolver:
    def __init__(self, tree: Node):
        self.tree = tree
        self.globals = _builtins()
        # Only used to diagnose type-before-use, never to resolve a forward reference.
        self.type_names = {d["name"]["text"] for d in tree["declarations"]
                           if d["kind"] in {"entity", "enum", "record", "sequence"}}
        self.bindings: dict[str, _Symbol] = {}
        self.references: dict[str, dict[str, str]] = {}
        self.term_types: dict[str, str] = {}
        self.rules: set[str] = set()

    def _unique_global(self, name: Node):
        if name["text"] in self.globals:
            _error("NAME", "DUPLICATE_NAME", name, f"Global name already declared: {name['text']}.")

    def _use(self, name: Node, path: str, roles: set[str], *, type_position=False) -> _Symbol:
        text = name["text"]
        symbol = self.bindings.get(text) or self.globals.get(text)
        if symbol is None:
            if type_position and text in self.type_names:
                _error("NAME", "TYPE_BEFORE_USE", name, f"Declare type {text} before use.")
            _error("NAME", "UNKNOWN_NAME", name, f"Unknown or out-of-scope name: {text}.")
        if symbol.role not in roles:
            _error("TYPE", "WRONG_ROLE", name, f"Expected {' or '.join(sorted(roles))}; {text} is {symbol.role}.")
        self.references[path] = symbol.reference()
        return symbol

    def _type(self, name: Node, path: str) -> str:
        self._use(name, path, {"type"}, type_position=True)
        return name["text"]

    def _entity(self, type_name: str) -> bool:
        return self.globals[type_name].entity

    def _declaration(self, node: Node, path: str):
        name = node["name"]
        text = name["text"]
        kind = node["kind"]
        target = ("decl", path + "/name")
        self._unique_global(name)
        if kind in {"entity", "enum", "record", "sequence"}:
            # Resolve all type dependencies before adding the type itself.
            if kind == "record":
                seen = set()
                for i, field in enumerate(node["fields"]):
                    label = field["name"]
                    if label["text"] in seen:
                        _error("NAME", "DUPLICATE_NAME", label, f"Duplicate record field: {label['text']}.")
                    seen.add(label["text"])
                    self._type(field["type"], f"{path}/fields/{i}/type")
            elif kind == "sequence":
                self._type(node["element_type"], path + "/element_type")
            self.globals[text] = _Symbol("type", target, entity=kind == "entity")
            if kind == "enum":
                for i, member in enumerate(node["members"]):
                    self._unique_global(member)
                    self.globals[member["text"]] = _Symbol("constant", ("decl", f"{path}/members/{i}"), text)
            return
        parameters = []
        for i, parameter in enumerate(node["parameters"]):
            type_name = self._type(parameter, f"{path}/parameters/{i}")
            if kind == "action" and i == 0 and not self._entity(type_name):
                _error("TYPE", "NONENTITY_ACTOR", parameter, "Action first parameter must be an entity type.")
            parameters.append(type_name)
        return_type = self._type(node["return_type"], path + "/return_type") if kind == "value" else None
        self.globals[text] = _Symbol(kind, target, return_type, parameters=tuple(parameters))

    def _binder(self, node: Node, path: str) -> str:
        binder, domain = node["binder"], node["domain"]
        text = binder["text"]
        if text in self.bindings or text in self.globals:
            _error("NAME", "SHADOWED_NAME", binder, f"Binder shadows a visible name: {text}.")
        type_name = self._type(domain, path + "/domain")
        if not self._entity(type_name):
            _error("TYPE", "NONENTITY_BINDER", domain, "A quantifier domain must be an entity type.")
        self.bindings[text] = _Symbol("binding", ("decl", path + "/binder"), type_name)
        return text

    def _match(self, actual: str, expected: str, node: Node):
        if actual != expected:
            _error("TYPE", "WRONG_TYPE", node, f"Expected {expected}; found {actual}.")

    def _args(self, args: list[Node], path: str, expected: tuple[str, ...], callee: Node):
        if len(args) != len(expected):
            _error("TYPE", "WRONG_ARITY", callee, f"Expected {len(expected)} arguments; found {len(args)}.")
        for i, (arg, type_name) in enumerate(zip(args, expected)):
            self._match(self._term(arg, f"{path}/{i}"), type_name, arg)

    def _call(self, node: Node, path: str, role: str) -> _Symbol:
        callee = node["callee"]
        symbol = self._use(callee, path + "/callee", {role})
        self._args(node["args"], path + "/args", symbol.parameters, callee)
        return symbol

    def _term(self, node: Node, path: str) -> str:
        kind = node["kind"]
        if kind == "integer":
            type_name = "Integer"
        elif kind == "quantity":
            type_name = {"bytes": "Bytes", "seconds": "Seconds"}[node["unit"]]
        elif kind == "name":
            type_name = self._use(node, path, {"binding", "constant"}).type_name
        elif kind == "value_call":
            type_name = self._call(node, path, "value").type_name
        else:
            raise ValueError("Unexpected term node")
        if type_name is None:
            raise ValueError("Missing type for term")
        self.term_types[path] = type_name
        return type_name

    def _formula(self, node: Node, path: str):
        kind = node["kind"]
        if kind == "predicate_call":
            self._call(node, path, "predicate")
        elif kind == "comparison":
            left = self._term(node["left"], path + "/left")
            right = self._term(node["right"], path + "/right")
            self._match(right, left, node["right"])
            if node["operator"] not in {"=", "!="} and left not in ORDERED:
                _error("TYPE", "INVALID_ORDER", node, f"Ordering is not defined for {left}.")
        elif kind in {"not", "group"}:
            self._formula(node["formula"], path + "/formula")
        elif kind in {"and", "or"}:
            for i, child in enumerate(node["formulas"]):
                self._formula(child, f"{path}/formulas/{i}")
        elif kind == "quantifier":
            binder = self._binder(node, path)
            try:
                self._formula(node["formula"], path + "/formula")
            finally:
                del self.bindings[binder]
        else:
            raise ValueError("Unexpected formula node")

    def _body(self, body: list[Node], path: str):
        for i, node in enumerate(body):
            p = f"{path}/{i}"
            kind = node["kind"]
            if kind == "for_all_clause":
                binder = self._binder(node, p)
                try:
                    self._body(node["body"], p + "/body")
                finally:
                    del self.bindings[binder]
            elif kind == "if":
                self._formula(node["condition"], p + "/condition")
                self._body(node["then_body"], p + "/then_body")
                if node["else_body"] is not None:
                    self._body(node["else_body"], p + "/else_body")
            elif kind == "must":
                self._formula(node["formula"], p + "/formula")
            elif kind == "action_clause":
                actor = self._term(node["actor"], p + "/actor")
                if not self._entity(actor):
                    _error("TYPE", "NONENTITY_ACTOR", node["actor"], "Action subject must be an entity.")
                action = node["action"]
                symbol = self._use(action, p + "/action", {"action"})
                self._match(actor, symbol.parameters[0], node["actor"])
                self._args(node["args"], p + "/args", symbol.parameters[1:], action)
            else:
                raise ValueError("Unexpected clause node")

    def resolve(self) -> Node:
        for i, declaration in enumerate(self.tree["declarations"]):
            self._declaration(declaration, f"/declarations/{i}")
        for i, rule in enumerate(self.tree["rules"]):
            name = rule["name"]
            if name["text"] in self.rules:
                _error("NAME", "DUPLICATE_NAME", name, f"Duplicate rule ID: {name['text']}.")
            self.rules.add(name["text"])
            self._body(rule["body"], f"/rules/{i}/body")
        return dict(tree=self.tree, references=dict(sorted(self.references.items())),
                    term_types=dict(sorted(self.term_types.items())))


def _validate(parsed: Node) -> Node:
    # Do not expose the syntax tree or partial maps on any validation failure.
    tree = parsed.pop("tree")
    parsed["tool_version"] = TOOL_VERSION
    if parsed["status"] != "parsed":
        return parsed
    try:
        ast = _Resolver(tree).resolve()
    except ParseError as exc:
        return _record(parsed, exc)
    except (RecursionError, MemoryError):
        return _record(parsed, ParseError("INTERNAL", "RESOURCE_LIMIT", None, "Resolver resource limit reached."))
    except Exception:
        return _record(parsed, ParseError("INTERNAL", "INTERNAL_FAILURE", None, "Unexpected resolver failure."))
    parsed["status"], parsed["ast"] = "valid", ast
    return parsed


def validate_bytes(source: bytes, candidate_id: str, candidate_blob: str) -> Node:
    """Return the complete validated AST only on structural success."""
    return _validate(parse_bytes(source, candidate_id, candidate_blob))


def validate_file(path: str | Path, candidate_id: str, candidate_blob: str) -> Node:
    """Validate one exact body file with the parser's bounded acquisition contract."""
    return _validate(parse_file(path, candidate_id, candidate_blob))
