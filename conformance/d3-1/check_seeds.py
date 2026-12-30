"""Check authored D3.1 fixture representation, not CSPE syntax or semantics."""
import hashlib
import json
import re
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent
CANDIDATE = "6fd493f2f7e53cfaee747dc0f51265ba64075e53"
REPRESENTATION = "d3-ast-1"


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def pointer(tree, path):
    for part in path.split("/")[1:]:
        key = part.replace("~1", "/").replace("~0", "~")
        tree = tree[int(key)] if isinstance(tree, list) else tree[key]
    return tree


def strip_spans(value):
    if isinstance(value, dict):
        return {k: strip_spans(v) for k, v in value.items() if k != "span"}
    if isinstance(value, list):
        return [strip_spans(v) for v in value]
    return value


def inspect(ast, source):
    tree, refs, types = ast["tree"], ast["references"], ast["term_types"]
    require(tree["span"] == [0, len(source)], "root span")
    uses, terms, definitions, kinds = set(), set(), set(), set()
    builtins = {"Integer", "Bytes", "Text", "Event", "Snapshot", "INITIAL",
                "FINAL", "pre", "post", "before", "Time", "Seconds", "advance"}

    def walk(node, path, parent=None, role=None, visible=()):
        kind = node["kind"]
        kinds.add(kind)
        a, z = node["span"]
        require(0 <= a < z <= len(source), f"bad span: {path}")
        if parent:
            pa, pz = parent["span"]
            require(pa <= a < z <= pz, f"outside parent: {path}")
            require(not source[a:a+1].isspace() and not source[z-1:z].isspace(),
                    f"span edge: {path}")
        raw = source[a:z].decode("utf-8")
        if kind == "name":
            require(raw == node["text"], f"name span: {path}: {raw}")
            require(not (a and re.match(rb"[A-Za-z0-9_]", source[a-1:a]))
                    and not re.match(rb"[A-Za-z0-9_]", source[z:z+1]),
                    f"partial name token: {path}")
        if kind == "integer":
            require(raw == node["value"], f"integer span: {path}")
        if kind == "quantity":
            require(" ".join(raw.split()) == node["value"] + " " + node["unit"],
                    f"quantity span: {path}")
        if role in {"term", "use"} and kind == "name":
            uses.add(path)
            target = refs[path]
            if "builtin" in target:
                require(target["builtin"] == node["text"] and node["text"] in builtins,
                        f"builtin mismatch: {path}")
            else:
                dest = target["decl"]
                require(pointer(tree, dest)["text"] == node["text"], f"target spelling: {path}")
                if dest.endswith("/binder"):
                    require(dest in visible, f"inaccessible binder: {path}")
        if role == "definition":
            definitions.add(path)
        if role == "term":
            terms.add(path)
            if kind == "integer":
                require(types[path] == "Integer", f"integer type: {path}")
            elif kind == "quantity":
                require(types[path] == {"bytes": "Bytes", "seconds": "Seconds"}[node["unit"]],
                        f"quantity type: {path}")

        for key, value in node.items():
            if not isinstance(value, (dict, list)) or key == "span":
                continue
            p = path + "/" + key
            child_role = None
            if key in {"parameters", "return_type", "element_type", "type", "domain", "callee", "action"}:
                child_role = "use"
            elif key in {"left", "right", "actor", "args"}:
                child_role = "term"
            elif key in {"members", "binder"} or (key == "name" and kind not in {"rule", "field"}):
                child_role = "definition"
            child_visible = visible
            if kind in {"quantifier", "for_all_clause"} and key in {"formula", "body"}:
                child_visible += (path + "/binder",)
            if isinstance(value, dict):
                walk(value, p, node, child_role, child_visible)
            else:
                for i, item in enumerate(value):
                    walk(item, p + "/" + str(i), node, child_role, child_visible)

    walk(tree, "")
    require(set(refs) == uses, "missing or extra reference")
    require(set(types) == terms, "missing or extra term type")
    require(all(v.get("decl") in definitions for v in refs.values() if "decl" in v),
            "reference target is not a declaring identifier")
    return kinds, len(uses), len(terms)


def main():
    data = json.loads((ROOT / "fixtures.json").read_text(encoding="utf-8"))
    schema = json.loads((ROOT / "ast.schema.json").read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema)
    require(data["candidate_blob"] == CANDIDATE and data["representation"] == REPRESENTATION,
            "dataset pin")
    ids, positives, kinds = set(), {}, set()
    negatives = 0
    for case in data["cases"]:
        key, expected = case["id"], case["expected"]
        require(key not in ids, f"duplicate case {key}")
        ids.add(key)
        source = case["source"].encode("utf-8")
        if expected["status"] == "valid":
            require(case["candidate_id"] == "D2-C1" and case["candidate_blob"] == CANDIDATE,
                    f"positive pin {key}")
            require(expected["exit_code"] == 0, f"positive exit {key}")
            ast = expected["ast"]
            validator.validate(ast)
            observed, refs, terms = inspect(ast, source)
            kinds |= observed
            positives[key] = (ast, hashlib.sha256(source).hexdigest())
            print(f"{key}: {refs} reference uses, {terms} term types; sha256={positives[key][1]}")
        else:
            require(expected["status"] == "invalid" and expected["exit_code"] == 1
                    and expected["ast"] is None and expected["diagnostic"]["code"]
                    and expected["diagnostic"]["phase"], f"negative seed {key}")
            if expected["diagnostic"]["phase"] != "VERSION":
                require(case["candidate_id"] == "D2-C1" and case["candidate_blob"] == CANDIDATE,
                        f"negative pin {key}")
            negatives += 1
    first, wrap = positives["all-kinds"], positives["all-kinds-wrapped-crlf"]
    require(first[1] != wrap[1] and first[0] != wrap[0], "distinct physical representations")
    require(strip_spans(first[0]) == strip_spans(wrap[0]), "wrapped AST mismatch")
    expected_kinds = {"fragment", "entity", "enum", "record", "sequence", "field",
                      "predicate", "value", "action", "rule", "for_all_clause", "if",
                      "must", "action_clause", "predicate_call", "comparison", "not",
                      "group", "and", "or", "quantifier", "name", "integer", "quantity",
                      "value_call"}
    require(kinds == expected_kinds, "AST kind seed coverage")
    print(f"PASS: {len(positives)} positive, {negatives} negative seed records; "
          f"{len(kinds)} AST kinds; schema, spans, use/term coverage and wrap projection.")


if __name__ == "__main__":
    main()
